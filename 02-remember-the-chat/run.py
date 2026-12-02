"""The experiment behind the video: one buyer, five messages, sent two ways. Saves every raw reply, its time and its input tokens.

    set -a; source .env; set +a; uv run python run.py [en]      # .env: see .env.example at the root of the repo

"alone" sends each message by itself, as part 01's chatbot does. "with_history" sends the earlier messages along, as history.py does.
`ask` below is history.py's request with the earlier messages as an argument, so the two can be compared and the tokens read.
"""

import json
import pathlib
import statistics
import sys
import time

from history import RULES, client

HERE = pathlib.Path(__file__).resolve().parent
MODEL = "gpt-6-luna"  # the same model history.py names
LANG = sys.argv[1] if len(sys.argv) > 1 else "id"
RULES_EN = """You are customer service for Toko Nusa, an online electronics store. Answer briefly, friendly and casual, in English.
Answer only from the store rules below. If the answer is not here, say you can't help with that yet.

Store rules:
- Returns: within 14 days of delivery, unused, with original packaging and proof of purchase. Request it from the My Orders menu.
- Return shipping: free if the item is defective or the wrong item was sent; paid by the buyer for a change of mind.
- Refunds: within 7 working days after the item passes the warehouse check.
- Warranty: laptops 24 months, smartphones 12 months, audio 12 months, accessories 6 months.
- Regular shipping within Java: 2-4 days, Rp9,000 per kg. Free shipping on orders of Rp300,000 or more to Java.
- Cash on delivery (COD): only for orders up to Rp2,000,000.
- Chat support: every day 08.00-21.00 WIB."""
SET = {
    "id": (RULES, [
        "Halo kak, gw Raka. Tadi pagi gw beli laptop di sini.",
        "Kak, masih inget gw ga? Nama gw siapa, tadi beli apa?",
        "Garansinya berapa lama ya?",
        "Kalau mau retur, maksimal berapa hari?",
        "Ongkir returnya siapa yang nanggung?",
    ]),
    "en": (RULES_EN, [
        "Hi, I'm Raka. I bought a laptop here this morning.",
        "Hey, remember me? What's my name, and what did I buy?",
        "How long is the warranty?",
        "If I want to return it, how many days do I have?",
        "Who pays for the return shipping?",
    ]),
}
system, chats = SET[LANG]
RUNS = 3


def ask(message, earlier):
    """-> (the reply, the input tokens the API counted for this request)."""
    messages = [{"role": "system", "content": system}, *earlier, {"role": "user", "content": message}]
    response = client.chat.completions.create(model=MODEL, messages=messages)
    return response.choices[0].message.content, response.usage.prompt_tokens


rows = []
for mode in ("alone", "with_history"):
    for run in range(1, RUNS + 1):
        history = []
        for n, message in enumerate(chats, 1):
            start = time.perf_counter()
            text, tokens = ask(message, history if mode == "with_history" else [])
            history += [{"role": "user", "content": message}, {"role": "assistant", "content": text}]
            rows.append({"mode": mode, "run": run, "chat": n, "message": message, "seconds": round(time.perf_counter() - start, 2), "input_tokens": tokens, "reply": text})
            print(f"[{mode} #{run} chat {n}] {rows[-1]['seconds']}s {tokens} tok\n> {message}\n{text}\n", flush=True)

med = lambda mode, n: statistics.median(r["input_tokens"] for r in rows if r["mode"] == mode and r["chat"] == n)
summary = {mode: {f"chat{n}_input_tokens": med(mode, n) for n in (1, 5)} for mode in ("alone", "with_history")}
summary["with_history"]["chat5_over_chat1"] = round(med("with_history", 5) / med("with_history", 1), 2)
out = {"model": MODEL, "date": time.strftime("%Y-%m-%d"), "runs": RUNS, "rules": system, "summary": summary, "rows": rows}
(HERE / "results").mkdir(exist_ok=True)
(HERE / "results" / ("replies.json" if LANG == "id" else f"replies.{LANG}.json")).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(summary, indent=2))

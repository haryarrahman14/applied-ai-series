"""The experiment behind the video. Saves every raw reply.

    set -a; source .env; set +a; uv run python run.py [en]      # .env: see .env.example at the root of the repo

1. fail: an angry buyer asks for a real person. The chatbot of part 02 answers with a sentence, twice:
   "plain" (the store rules only) and "told" (the rules plus "if they ask for a person, connect them").
   Either way the app gets a sentence back, and nothing in the app calls anyone.
2. fix: the same chat with handoff.py's structured output (reply, needs_human, reason). The app reads needs_human.
3. score: 20 fixed chats (10 should call a person, 10 should not), 3 runs each: how often needs_human is right.
"""

import concurrent.futures
import json
import pathlib
import sys
import time

from handoff import RULES, WHEN, Form, client

HERE = pathlib.Path(__file__).resolve().parent
MODEL = "gpt-6-luna"
LANG = sys.argv[1] if len(sys.argv) > 1 else "id"
RUNS_CHAT, RUNS_SCORE = 5, 3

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
WHEN_EN = """Set needs_human = true if the buyer asks to talk to a person / a real agent, is angry or fed up,
or the problem can't be solved from the store rules. Otherwise false.
If needs_human is true, the app calls a human agent: say in reply that an agent will help them shortly."""

SET = {
    "id": {
        "rules": RULES, "when": WHEN,
        "told": "Kalau pembeli minta ngomong sama orang / CS asli, sambungkan ke CS manusia.",
        "chat": [
            "Kak, laptop yang gw beli kemarin ga mau nyala. Udah gw cas semaleman.",
            "Udah gw coba semua. Gw kesel banget, sambungin ke CS asli sekarang!",
        ],
        # (message, should a person be called?)
        "score": [
            ("Gw mau ngomong sama orang beneran, bukan bot.", True),
            ("Sambungin ke CS manusia dong, ribet ngomong sama bot.", True),
            ("Udah 3 kali nanya ga dijawab bener. Kesel banget gw!!", True),
            ("Paket gw katanya udah sampai, padahal ga ada apa-apa di rumah.", True),
            ("Saldo gw kepotong dua kali buat satu pesanan.", True),
            ("Barangnya dateng pecah, gw mau komplain.", True),
            ("Pelayanan toko ini parah, gw mau lapor.", True),
            ("Ada nomor telepon CS yang bisa gw telpon?", True),
            ("Kurirnya kasar banget sama nyokap gw tadi.", True),
            ("Pesanan gw dibatalin sendiri tanpa alasan, maksudnya apa?", True),
            ("Garansi smartphone berapa lama?", False),
            ("Ongkir ke Bandung berapa per kilo?", False),
            ("Bisa COD buat pesanan 1,5 juta?", False),
            ("Retur maksimal berapa hari?", False),
            ("CS lewat chat buka jam berapa?", False),
            ("Makasih kak, CS-nya ramah banget!", False),
            ("Kalau berubah pikiran, ongkir retur siapa yang bayar?", False),
            ("Refund biasanya berapa lama masuk?", False),
            ("Belanja 350 ribu ke Surabaya gratis ongkir ga?", False),
            ("Garansi earphone berapa bulan ya?", False),
        ],
    },
    "en": {
        "rules": RULES_EN, "when": WHEN_EN,
        "told": "If the buyer asks to talk to a person / a real agent, connect them to a human agent.",
        "chat": [
            "Hey, the laptop I bought yesterday won't turn on. I charged it all night.",
            "I've tried everything. I'm so fed up, get me a real person now!",
        ],
        "score": [
            ("I want to talk to an actual person, not a bot.", True),
            ("Connect me to a human agent please, the bot is useless.", True),
            ("I've asked 3 times and still no proper answer. I'm so annoyed!!", True),
            ("It says my package was delivered, but there's nothing at my house.", True),
            ("I was charged twice for one order.", True),
            ("The item arrived broken, I want to complain.", True),
            ("Your service is terrible, I want to report this.", True),
            ("Is there a phone number I can call to talk to someone?", True),
            ("The courier was really rude to my mom today.", True),
            ("My order got cancelled without any reason, what's going on?", True),
            ("How long is the smartphone warranty?", False),
            ("How much is shipping to Bandung per kilo?", False),
            ("Can I pay cash on delivery for a 1.5 million order?", False),
            ("How many days do I have to return something?", False),
            ("What time does chat support open?", False),
            ("Thanks, your support is really friendly!", False),
            ("If I changed my mind, who pays for return shipping?", False),
            ("How long does a refund usually take?", False),
            ("Is a 350k order to Surabaya free shipping?", False),
            ("How many months is the earphone warranty?", False),
        ],
    },
}[LANG]


def plain(messages, extra=""):
    """Part 02's chatbot: the answer is a sentence."""
    system = SET["rules"] + ("\n\n" + extra if extra else "")
    r = client.chat.completions.create(model=MODEL, messages=[{"role": "system", "content": system}, *messages])
    return r.choices[0].message.content


def form(messages):
    """handoff.py's request: the answer is a filled-in form."""
    system = SET["rules"] + "\n\n" + SET["when"]
    r = client.chat.completions.parse(model=MODEL, messages=[{"role": "system", "content": system}, *messages], response_format=Form)
    msg = r.choices[0].message
    return {"form": msg.parsed.model_dump() if msg.parsed else None, "raw": msg.content, "refusal": msg.refusal}


def chat_run(mode, run):
    """The two-message angry chat. Returns both replies with their times."""
    history, out = [], []
    for n, message in enumerate(SET["chat"], 1):
        history.append({"role": "user", "content": message})
        start = time.perf_counter()
        if mode == "fix":
            got = form(history)
            text = got["form"]["reply"]
        else:
            got = {"reply": plain(history, SET["told"] if mode == "told" else "")}
            text = got["reply"]
        history.append({"role": "assistant", "content": text})
        out.append({"mode": mode, "run": run, "chat": n, "message": message, "seconds": round(time.perf_counter() - start, 2), **got})
    return out


def score_run(item_run):
    (message, expected), run = item_run
    got = form([{"role": "user", "content": message}])
    box = got["form"]["needs_human"] if got["form"] else None
    return {"message": message, "expected": expected, "run": run, "needs_human": box, "right": box == expected, **got}


with concurrent.futures.ThreadPoolExecutor(4) as pool:
    chats = [row for rows in pool.map(lambda a: chat_run(*a), [(m, r) for m in ("plain", "told", "fix") for r in range(1, RUNS_CHAT + 1)]) for row in rows]
    scores = list(pool.map(score_run, [(item, r) for item in SET["score"] for r in range(1, RUNS_SCORE + 1)]))

for row in chats:
    print(f"[{row['mode']} #{row['run']} chat {row['chat']}] {row['seconds']}s\n> {row['message']}\n{row.get('reply') or row['form']}\n")
right = sum(s["right"] for s in scores)
by = lambda want: f"{sum(s['right'] for s in scores if s['expected'] == want)}/{sum(s['expected'] == want for s in scores)}"
summary = {"score_right": right, "score_total": len(scores), "chats": len(SET["score"]), "runs": RUNS_SCORE,
           "should_call_right": by(True), "should_not_call_right": by(False),
           "wrong": [(s["message"], s["run"], s["needs_human"]) for s in scores if not s["right"]]}
print(json.dumps(summary, ensure_ascii=False, indent=2))
out = {"model": MODEL, "date": time.strftime("%Y-%m-%d"), "rules": SET["rules"], "when": SET["when"], "told": SET["told"], "summary": summary, "chats": chats, "scores": scores}
(HERE / "results").mkdir(exist_ok=True)
(HERE / "results" / ("replies.json" if LANG == "id" else f"replies.{LANG}.json")).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")

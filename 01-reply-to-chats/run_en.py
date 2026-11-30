"""The English recording for the bassically.en video: the same rules in English, the retur question, with and without them.

    set -a; source .env; set +a; uv run python run_en.py      # .env: see .env.example at the root of the repo
"""

import json
import os
import pathlib
import time

HERE = pathlib.Path(__file__).resolve().parent

from chatbot import reply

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
QUESTION = "Hi, I bought a laptop 5 days ago. Can I return it?"

rows = []
for label, system in (("no_system_prompt", None), ("with_system_prompt", RULES_EN)):
    for run in range(3):
        start = time.perf_counter()
        text = reply(QUESTION, system)
        rows.append({"question": QUESTION, "mode": label, "run": run + 1, "seconds": round(time.perf_counter() - start, 2), "chars": len(text), "reply": text})
        print(f"[{label} #{run + 1}] {rows[-1]['seconds']}s {len(text)} chars\n{text}\n")
out = {"model": os.environ["LLM_MODEL"], "date": time.strftime("%Y-%m-%d"), "rules": RULES_EN, "rows": rows}
(HERE / "results/replies.en.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")

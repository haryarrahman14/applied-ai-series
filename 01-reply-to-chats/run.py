"""Asks the same customer questions with and without the shop's rules; saves every raw reply and its time.

    set -a; source .env; set +a; uv run python run.py      # .env: see .env.example at the root of the repo
"""

import json
import os
import pathlib
import statistics
import time

HERE = pathlib.Path(__file__).resolve().parent

from chatbot import RULES, reply

QUESTIONS = [
    "Kak, laptop yang gw beli 5 hari lalu bisa diretur ga?",
    "Garansi laptop berapa lama ya?",
    "Ongkir ke Bandung berapa? Sampenya berapa hari?",
    "Bisa COD ga kak?",
    "Pesanan gw udah sampe mana ya?",  # not in the rules: level 1 cannot look anything up
]
RUNS = 3

rows = []
for question in QUESTIONS:
    for label, system in (("no_system_prompt", None), ("with_system_prompt", RULES)):
        for run in range(RUNS):
            start = time.perf_counter()
            text = reply(question, system)
            seconds = round(time.perf_counter() - start, 2)
            rows.append({"question": question, "mode": label, "run": run + 1, "seconds": seconds, "chars": len(text), "reply": text})
            print(f"[{label} #{run + 1}] {seconds}s {len(text)} chars\n{text}\n")

summary = {
    mode: {
        "median_seconds": statistics.median(r["seconds"] for r in rows if r["mode"] == mode),
        "median_chars": statistics.median(r["chars"] for r in rows if r["mode"] == mode),
        "calls": sum(r["mode"] == mode for r in rows),
    }
    for mode in ("no_system_prompt", "with_system_prompt")
}
out = {"model": os.environ["LLM_MODEL"], "date": time.strftime("%Y-%m-%d"), "runs_per_question": RUNS, "summary": summary, "rows": rows}
(HERE / "results").mkdir(exist_ok=True)
(HERE / "results/replies.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(summary, indent=2))

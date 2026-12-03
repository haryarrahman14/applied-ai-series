"""Level 1, "Call a person": the AI model does not only write a reply. It fills in a small form, and the app reads one box of that form to call a person."""

import pathlib
import sys

from pydantic import BaseModel

# Part 01's chatbot: the same store rules and the same client. Its folder has one name in the public repo and another in the working one.
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "01-reply-to-chats"), str(ROOT / "01-bales-chat")]
from chatbot import RULES, client  # noqa: E402

WHEN = """Isi needs_human = true kalau pembeli minta ngomong sama orang / CS asli, marah atau kesal,
atau masalahnya tidak bisa diselesaikan dari aturan toko. Selain itu false.
Kalau needs_human true, aplikasi yang memanggil CS manusia: di reply bilang CS-nya segera bantu."""


class Form(BaseModel):
    reply: str          # what the buyer reads
    needs_human: bool   # the box the app reads
    reason: str         # why, for the person who takes over


history = []  # the conversation so far, kept by the app (part 02)


def call_human(reason):
    print(f"🔔 Memanggil CS manusia. Alasan: {reason}")


def reply(message):
    history.append({"role": "user", "content": message})
    response = client.chat.completions.parse(
        model="gpt-6-luna",
        messages=[
            {"role": "system", "content": RULES + "\n\n" + WHEN},
            *history,
        ],
        response_format=Form,   # "answer by filling in this form"
    )
    form = response.choices[0].message.parsed
    history.append({"role": "assistant", "content": form.reply})
    if form.needs_human:        # the app, not the AI model, calls the person
        call_human(form.reason)
    return form.reply


if __name__ == "__main__":
    while True:
        print(reply(input("Pembeli: ")))

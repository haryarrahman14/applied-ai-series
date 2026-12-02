"""Level 1, "Remember the chat": the AI model remembers nothing. The app keeps the conversation and sends all of it again with every new message."""

import pathlib
import sys

# Part 01's chatbot: the same store rules and the same client. Its folder has one name in the public repo and another in the working one.
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "01-reply-to-chats"), str(ROOT / "01-bales-chat")]
from chatbot import RULES, client  # noqa: E402

history = []  # the conversation so far: the app keeps it, not the AI model


def reply(message):
    history.append({"role": "user", "content": message})
    response = client.chat.completions.create(
        model="gpt-6-luna",
        messages=[
            {"role": "system", "content": RULES},   # the store's rules, as in part 01
            *history,                               # every earlier message, then the new one
        ],
    )
    text = response.choices[0].message.content
    history.append({"role": "assistant", "content": text})
    return text


if __name__ == "__main__":
    while True:
        print(reply(input("Pembeli: ")))

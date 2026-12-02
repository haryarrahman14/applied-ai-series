# 02 · Remember the chat

**How does a chatbot remember your last message?**

**It doesn't. The app keeps the conversation and sends all of it again with every new message.**

- The AI model remembers nothing between two requests.
- The app keeps the earlier messages, like a pile of notes.
- Every new message goes out together with that pile.

## The result

Same code, same model, same two messages:

1. "Hi, I'm Raka. I bought a laptop here this morning."
2. "Hey, remember me? What's my name, and what did I buy?"

**Each message sent alone**, the second answer was:

> Sorry, I can’t see your past chats or order details, so I don’t know your name or what you bought. You can check your order in the My Orders menu.

**With the earlier messages sent along**, it was:

> You’re Raka, and you bought a laptop.

It forgot in 3 of 3 runs, and remembered in 3 of 3.

![The chatbot's reply on a phone, with "I don't know your name" highlighted, while the buyer on the beach scratches their head](proof/1-forgot.jpg)

*Sent alone: one message earlier the buyer said their name.*

![The same question again, answered "You're Raka", and the robot behind the counter has a pile of chat notes](proof/2-remembers.jpg)

*Same question, same model. The only change: the earlier messages go along.*

## Why

- A request to an AI model is a fresh start. Nothing from the previous request is kept on its side.
- So the app keeps the conversation, and sends the whole of it every time. The model reads it all again, then answers.

![The robot at the counter gets the pile of chat notes together with the new message](proof/3-inside.jpg)

## What it costs

The longer the conversation, the more text goes out with each message. Input tokens per request, five messages in a row:

| Message | Sent alone | With the earlier messages |
|---|---:|---:|
| 1 | 238 | 238 |
| 2 | 239 | 277 |
| 3 | 230 | 304 |
| 4 | 238 | 338 |
| 5 | 231 | 391 |

By the fifth message the app sends **1.6 times** more text than on the first. Most of the 238 is the store's rules, which go out every time anyway; the pile of notes is what grows.

![A pile of five chat notes in front of the robot, and the number 1.6 times](proof/4-grows.jpg)

## The code

The whole change from part 01: a list that keeps the conversation, sent along with every request.

```python
from chatbot import RULES, client   # part 01: the store's rules and the client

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
```

- `history` is an ordinary list. Each message is added to it, and so is each reply.
- `"user"` marks what the customer wrote, `"assistant"` what the chatbot answered.
- Take `*history` out and you have part 01's chatbot again: it forgets.

[`history.py`](history.py) is this program. The store's rules are in [part 01's `chatbot.py`](../01-reply-to-chats/chatbot.py), in Indonesian, because the store is.

## Run it

From the root of the repo, with `.env` filled in (see the root README):

```sh
set -a; source .env; set +a
uv run python 02-remember-the-chat/history.py      # chat with it; it remembers until you stop it (1 call per message)
uv run python 02-remember-the-chat/run.py          # 5 messages x alone/with history x 3 = 30 calls -> results/replies.json
uv run python 02-remember-the-chat/run.py en       # the same in English, 30 calls -> results/replies.en.json
```

To use another model, change `"gpt-6-luna"` in `history.py` and `run.py` to one your provider has.

## What is in `results/`

- `replies.json`: every raw reply, its time and its input tokens; five Indonesian messages, three runs per mode.
- `replies.en.json`: the English run. The quotes and the table above come from this file.
- `measured.json`: the token medians per message, and the three replies to message 2 when it was sent alone.
- `with-history-refusals.json`: a later check (2026-12-01), three pairs of messages, five runs each, all with the history sent along.

Measured on 2026-11-30 with `gpt-6-luna` through an OpenAI-compatible API. Input tokens are the API's own count (`usage.prompt_tokens`).

## Limits

- One model, one provider, three runs per mode.
- Sending the history is not a guarantee. The rules say "answer only from the store rules", and now and then the model takes that literally: asked "What is my name?" in English right after "Hi, I am Raka.", it refused in 1 of 5 runs, with the history in front of it. The two messages from the video were answered with the name in 5 of 5. Raw replies: `results/with-history-refusals.json`.
- The five messages were sent one after another, not hours apart. The model keeps nothing between two requests either way.
- The conversation lives in memory: stop the program and it is gone. A real app stores it per customer.
- Nothing is ever dropped from the pile. A long conversation keeps growing, and so does the cost; real apps cut or summarise it.
- 1.6 times is for this conversation and these rules. Longer rules make the ratio smaller, longer chats make it larger.

Article: [How does a chatbot remember your last message?](https://haryarrahman.tech/blog/how-does-a-chatbot-remember-your-last-message)

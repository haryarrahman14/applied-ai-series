# 01 · Reply to chats

**What's actually inside a customer-service chatbot?**

**An AI model that is handed the store's rules with every message.**

- It does not know the store.
- It reads the rules each time, then writes a reply.
- The whole chatbot is 12 lines of code.

## The result

Same code, same model, same question: "I bought a laptop 5 days ago. Can I return it?"

**Without the store's rules**, it answered in 610 characters and ended with:

> If you tell me your country, retailer, and whether you bought it online or in-store, I can give you a more specific answer.

**With the store's rules**, it answered:

> Yes—if it’s unused and still in its original packaging, you can request a return within 14 days of delivery.

| | Without rules | With rules |
|---|---:|---:|
| Median time per reply | 4.2 s | 2.3 s |
| Median length | 171 characters | 85 characters |

![Without the rules, the chatbot's long reply ends by asking for the buyer's country and retailer](proof/1-wrong.jpg)

*Without the rules: the store's own chatbot asks which store.*

![With the rules, the same question is answered: within 14 days of delivery](proof/2-right.jpg)

*With the rules: one sentence, and it matches the store's policy.*

## Why

- Nobody told the model which store it works for, so it answered like a general assistant.
- The fix: the rules are sent along with every message, as plain text. That text is called a **system prompt**.

![A rule book and a chat bubble go to the AI model, and a reply comes out](proof/3-inside.jpg)

## The code

The whole chatbot, read from the top: the rules, then one request that sends the rules and the customer's message together.

```python
from openai import OpenAI

# The store's rules, as plain text. Shortened here to fit the page.
RULES = """You are customer service for Toko Nusa, an online electronics store.
Answer only from the store rules below.

Store rules:
- Returns: within 14 days of delivery, unused, with original packaging.
- Warranty: laptops 24 months, smartphones 12 months.
- Cash on delivery: only for orders up to Rp2,000,000.
"""

client = OpenAI()  # reads your key from the environment


def reply(message):
    response = client.chat.completions.create(
        model="gpt-6-luna",
        messages=[
            {"role": "system", "content": RULES},   # the store's rules
            {"role": "user", "content": message},   # what the customer wrote
        ],
    )
    return response.choices[0].message.content


print(reply("I bought a laptop 5 days ago. Can I return it?"))
```

- `RULES` is the page of rules. It is ordinary text, written by a person.
- `"system"` is where the rules go. `"user"` is where the customer's message goes.
- Whatever comes back is the reply.

[`chatbot.py`](chatbot.py) is this same program with the store's full rules, in Indonesian, because the store is. It is 12 lines of code, not counting the rules text and the two lines at the bottom that let you run the file.

## Run it

From the root of the repo, with `.env` filled in (see the root README):

```sh
set -a; source .env; set +a
uv run python 01-reply-to-chats/chatbot.py      # type a customer's question, get one reply (1 call)
uv run python 01-reply-to-chats/run.py          # 5 questions x with/without rules x 3 = 30 calls -> results/replies.json
uv run python 01-reply-to-chats/run_en.py       # the same question in English, 6 calls -> results/replies.en.json
```

`chatbot.py` always sends the rules. [`run.py`](run.py) is the experiment: it sends the same question once without the rules and once with them, so you can see the difference yourself.

To use another model, change `"gpt-6-luna"` in `chatbot.py` and `run.py` to one your provider has.

## What is in `results/`

- `replies.json`: every raw reply and its time, five Indonesian questions, three runs per mode. The timing table above comes from this file.
- `replies.en.json`: the English run the video shows.
- `measured.json`: line counts and the timing summary.

Measured on 2026-11-30 with `gpt-6-luna` through an OpenAI-compatible API, Python 3.14, `openai` 3.60.

## Limits

- One model, one provider, 15 replies per mode.
- 3 or 4 of every 15 replies took more than 10 seconds, in both modes. The cause was not measured.
- The rules fit on one page. A real store's do not; that is level 3.
- It cannot look anything up. Asked "where is my order?", it said it could not check from here; that is level 4.
- It forgets the previous message; that is the next part.

Article: [What's actually inside a customer-service chatbot?](https://haryarrahman.tech/blog/whats-inside-a-customer-service-chatbot)

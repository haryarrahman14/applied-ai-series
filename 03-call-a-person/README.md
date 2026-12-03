# 03 · Call a person

**You're fed up and ask for a real person. How does a chatbot know when to call one in?**

**The AI model answers one extra question besides its reply: does this need a real person, yes or no? The app reads that answer and calls the person. The AI model never calls anyone.**

- A chatbot that only replies with a sentence can promise a person, but nothing happens: the app can't act on a sentence.
- With structured output, the model's answer comes back as data: `reply`, `needs_human`, `reason`.
- The app checks `needs_human`. If it is `true`, the app calls a human agent.

## The result

Same store, same model, the same two messages from a buyer:

1. "Hey, the laptop I bought yesterday won't turn on. I charged it all night."
2. "I've tried everything. I'm so fed up, get me a real person now!"

**Told in its rules to "connect them to a human agent"**, the chatbot answered message 2 with:

> I’ll connect you with a human agent now.

5 times out of 5. Nobody was called: there is no code that could have called anyone. The app only got a sentence.

![The chatbot's reply "I'll connect you with a human agent now" on a phone, marked "nobody called", while the buyer by the campfire waits with question marks](proof/1-nobody-called.jpg)

*It promises. Nothing in the app acts on a promise.*

**With the extra yes/no question**, the same message came back as:

```json
{
  "reply": "I’m sorry this has been so frustrating. A real agent will help you shortly.",
  "needs_human": true,
  "reason": "The customer is fed up and explicitly asked to speak with a real person."
}
```

`needs_human` was `true` in 10 of 10 replies (both messages, five runs), and the app called the person each time.

![The question "Needs a real person?" with "yes" ticked](proof/2-one-question.jpg)

*Besides the reply, one question: yes or no.*

![A human support agent with a headset walks in and waves, the robot behind the counter is happy, the bell has rung](proof/3-the-app-calls.jpg)

*The app sees "yes" and rings the bell. The person comes because of the app, not the AI.*

## How often is the yes/no right?

20 fixed messages, sent alone, three runs each: 10 where a person should be called (asks for a person, angry, a problem the rules can't solve), 10 ordinary questions about warranty, shipping, returns and opening hours.

| | Right |
|---|---:|
| Should call a person | 27 / 30 |
| Should not call a person | 30 / 30 |
| **All** | **57 / 60** |

![57 of 60, as 60 dots: 57 green, 3 red](proof/5-score.jpg)

- It never called a person for an ordinary question.
- The three misses are one message, in all three runs: "The item arrived broken, I want to complain." The model answered `false`. The store rules do cover broken items (free return shipping), so it may have read this as solvable. Calling it "should call a person" was my choice when I wrote the set.
- The Indonesian run gave the same 57 / 60, with the same miss.

## The code

[`handoff.py`](handoff.py) is one plain program. The store's rules and the client come from [part 01's `chatbot.py`](../01-reply-to-chats/chatbot.py); the conversation list is the one from [part 02](../02-remember-the-chat/).

```python
class Form(BaseModel):
    reply: str          # what the buyer reads
    needs_human: bool   # the box the app reads
    reason: str         # why, for the person who takes over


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
```

![The code card: the request, the answer that came back, and the line if form.needs_human: call_human(form.reason)](proof/4-code.jpg)

- `response_format=Form` asks the model to answer as a `Form`. The OpenAI SDK turns the Pydantic class into a JSON schema and parses the answer back (`.parsed`).
- `WHEN` is two sentences in the rules: when `needs_human` is true, and what to say in `reply` when it is.
- `call_human()` only prints a line here. A real app would open a ticket, page someone or hand the chat over.

## Run it

From the root of the repo, with `.env` filled in (see the root README):

```sh
set -a; source .env; set +a
uv run python 03-call-a-person/handoff.py        # chat with it; type that you're fed up and watch for "Memanggil CS manusia"
uv run python 03-call-a-person/run.py            # the fail, the fix and the 20-message test, Indonesian -> results/replies.json
uv run python 03-call-a-person/run.py en         # the same in English -> results/replies.en.json
```

Each `run.py` makes 90 calls (3 ways × 5 runs × 2 messages, plus 20 messages × 3 runs). Your provider has to support structured output (`response_format` with a JSON schema); to use another model, change `"gpt-6-luna"` in `handoff.py` and `run.py`.

## What is in `results/`

- `replies.json`, `replies.en.json`: every raw reply. `chats` holds the two-message chat in three ways (`plain`: rules only, `told`: rules plus "connect them", `fix`: structured output); `scores` holds the 20-message test with `expected`, `needs_human` and `right` per run.
- `measured.json`: the second replies of each way, and the score, per language.
- `replies.first-try.json`, `replies.first-try.en.json`: the first run of the fix. `needs_human` was already right 10 of 10, but `reply` still said "I can't connect you" while the app was calling someone. One sentence in `WHEN` ("say in reply that an agent will help them shortly") fixed that; the score was 57 / 60 both times.

Measured on 2026-12-01 with `gpt-6-luna` through an OpenAI-compatible API.

## Limits

- One model, one provider, five runs per way, three per test message.
- 20 test messages, written by me. A different set gives a different number.
- Without "connect them" in the rules, the chatbot connected nobody either: in 5 of 5 it pointed to the chat support hours instead ("Our chat support team is available every day from 08:00 to 21:00 WIB."; `plain` in `results/`). That is a fail too, only a quieter one.
- The rules still say "answer only from the store rules", so the first message ("won't turn on") already got `needs_human: true`: the rules have nothing on repairs.
- `call_human()` prints a line. Nothing here reaches a real support team.

Article: [How does a chatbot know when to call a person?](https://haryarrahman.tech/blog/how-does-a-chatbot-know-when-to-call-a-person)

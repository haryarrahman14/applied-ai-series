# Applied AI series

**One customer-service chatbot, built up one level at a time.**

It starts as a bot that can only reply to chats. Level by level it learns to answer from documents, look things up, take actions with approval, and run in production where you can watch it.

Each part is one short video, one question, and code small enough to read in a minute.

![A rule book and a chat bubble go to the AI model, and a reply comes out](01-reply-to-chats/proof/3-inside.jpg)

## Parts

| # | Question | Short answer | Code | Article |
|---|---|---|---|---|
| 01 | What's actually inside a customer-service chatbot? | An AI model that is handed the store's rules with every message. 12 lines of code. | [01-reply-to-chats](01-reply-to-chats/) | [read](https://haryarrahman.tech/blog/whats-inside-a-customer-service-chatbot) |
| 02 | How does a chatbot remember your last message? | It doesn't. The app keeps the conversation and sends all of it again every time. | [02-remember-the-chat](02-remember-the-chat/) | [read](https://haryarrahman.tech/blog/how-does-a-chatbot-remember-your-last-message) |
| 03 | How does a chatbot know when to call a person? | Besides its reply, the AI model answers yes or no: does this need a real person? The app reads it and calls the person. | [03-call-a-person](03-call-a-person/) | [read](https://haryarrahman.tech/blog/how-does-a-chatbot-know-when-to-call-a-person) |

## The seven levels

| Level | The chatbot can | Technique |
|---|---|---|
| 1 | Reply to chats | one LLM call with a system prompt |
| 2 | Be checked | a small eval |
| 3 | Answer from documents | RAG |
| 4 | Read data | tool calling |
| 5 | Take actions | an agent with approval |
| 6 | Be used from outside | MCP |
| 7 | Run live, safely | tracing and guards |

## Run it

You need:

- [uv](https://docs.astral.sh/uv/)
- a key for any OpenAI-compatible server: a hosted provider, or a local one such as Ollama

Then:

```sh
cp .env.example .env          # fill in your key and your provider's address
set -a; source .env; set +a
uv run python 01-reply-to-chats/chatbot.py
```

Type a customer's question and you get one reply. The model's name is in `chatbot.py`; change it to one your provider has. Each part's README lists its other scripts and how many calls they make.

## What is real here

- **The store is made up.** Toko Nusa and its rules are the same in every part.
- **The replies are real.** Every reply quoted in a README, an article or a video is the model's own; the raw output is in each part's `results/`.
- **The numbers are measured**, on the date and model named next to them. Yours will differ.

## Follow

- Videos in English: [@bassically.en](https://www.instagram.com/bassically.en/)
- Videos in Bahasa Indonesia: [@dasarnya.id](https://www.instagram.com/dasarnya.id/)
- Articles: [haryarrahman.tech/blog](https://haryarrahman.tech/blog)

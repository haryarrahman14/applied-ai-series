# Applied AI series

One customer-service chatbot for a made-up electronics store (Toko Nusa), built up one level at a time: from a bot that only replies to chats, to one that looks things up, takes actions with approval, and can be watched in production.

Every part is one short video, one question, and code small enough to read in a minute. Each folder holds the example the video shows and the raw output it produced, so you can run it and compare.

Videos: [@bassically.en](https://www.instagram.com/bassically.en/) (English) and [@dasarnya.id](https://www.instagram.com/dasarnya.id/) (Bahasa Indonesia). Articles: [haryarrahman.tech/blog](https://haryarrahman.tech/blog).

## Parts

| # | Question | Short answer | Code | Article |
|---|---|---|---|---|
| 01 | What's actually inside a customer-service chatbot? | An AI model that is handed the store's rules with every message. 12 lines of code. | [01-reply-to-chats](01-reply-to-chats/) | [read](https://haryarrahman.tech/blog/whats-inside-a-customer-service-chatbot) |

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

You need [uv](https://docs.astral.sh/uv/) and a key for any OpenAI-compatible server (a hosted provider, or a local one such as Ollama).

```sh
cp .env.example .env          # then fill in the three values
set -a; source .env; set +a
uv run python 01-reply-to-chats/chatbot.py
```

Each part's README says what its scripts do and what they cost in calls.

## What is real here

- The store is made up. Its rules are the same in every part.
- Every reply quoted in a README, an article or a video is the model's own; the raw replies are in each part's `results/`.
- Numbers are measured on the date and model named next to them. Yours will differ.

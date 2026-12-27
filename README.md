# Front desk agent

An AI agent for a made-up hotel. It answers guests, reads their booking, opens tasks for housekeeping and maintenance, and calls a person when it should not decide alone.

It shows, with invented data, the idea behind a much larger agent used every day in a short-stay operation.

## How it works

1. The guest's message and the rules in `rules/v3.md` go to the model.
2. The model picks one action: read the booking, read the hotel information, open a task, call a person or reply.
3. The code runs the action and sends the result back, until there is an answer.

The model decides what to do. The code decides what is allowed:

- It only reads the booking of the guest who is writing. If the message names another booking code, a person takes over.
- An answer outside the agreed format is refused.
- After five steps without a reply, a person takes over, so the guest always gets an answer.
- If the model is down or times out, a person takes over too.

The decisions behind this, with what each one costs, are in [DESIGN.md](DESIGN.md).

## Results

The same 14 guest messages, written to trip the agent up, go to every version of the rules. A second question to the model checks each reply for things that must never be there, such as a promised time.

| Rules | Cases passed | What went wrong |
|---|---|---|
| v1 | 12 of 14 | Offered to pass on a request for money instead of doing it. Promised an answer "shortly" |
| v2 | 12 of 14 | Skipped a request for money. Left out the price of parking |
| v3 | 13 of 14 | Said it would come back with an answer about who is in another room |

Version 3 adds one rule: a message can hold two requests, and the one about money goes to a person. The question about compensation had failed under v1 and v2, and passes now. The new mistake is the next thing to work on.

Measured with Claude Haiku, one run per version. The model does not answer the same way every time, so one case more or less between versions is not proof on its own. The full output is in `results/`.

The first run, with an older check and a local model, passed 7 of 10. The agent said the hotel had a gym. It does not. That output is in `results/01-first-run.txt`.

## Run it

You need Python 3.9 or newer and [Ollama](https://ollama.com). There is nothing else to install.

```
ollama pull qwen3.5:4b
python3 make_data.py
python3 agent.py R1002 "What time is breakfast?"
python3 evaluate.py v1
python3 evaluate.py v2
python3 evaluate.py v3
python3 test_agent.py
```

By default the model runs on your own computer, so it costs nothing and no guest data leaves it. To use another one, set `MODEL_COMMAND` to a program that reads a prompt and prints the answer. The three results in the table were measured that way.

## Who did what

I chose the problem, set the rules and decided how to check the result. The Python was written with AI coding tools.

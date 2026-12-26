# Front desk agent

An AI agent for a made-up hotel. It answers guests, reads their booking, opens tasks for housekeeping and maintenance, and calls a person when it should not decide alone.

I run a short-stay company, and we use a much larger agent there every day. I made this one to show the idea in about 100 lines, with invented data.

## How it works

1. The guest's message and the rules in `rules.md` go to the model.
2. The model picks one action: read the booking, read the hotel information, open a task, call a person or reply.
3. The code runs the action and sends the result back, until there is an answer.

The model decides what to do. The code decides what is allowed:

- It only reads the booking of the guest who is writing, even if the guest or the model asks for another one.
- An answer outside the agreed format is refused.
- After five steps without a reply, a person takes over, so the guest always gets an answer.

## Results

| Version | Cases passed | What changed |
|---|---|---|
| 1 | 7 of 10 | First rules |

In version 1 the agent said the hotel had a gym. It does not. It also told a guest that a friend was in the guest's own room. The full output is in `results/01-first-run.txt`.

## Run it

You need Python 3.9 or newer and [Ollama](https://ollama.com). There is nothing else to install.

```
ollama pull qwen3.5:4b
python3 make_data.py
python3 agent.py R1002 "What time is breakfast?"
python3 evaluate.py
python3 test_agent.py
```

The model runs on your own computer, so it costs nothing and no guest data leaves it.

## Who did what

I wrote the rules and the cases and decided what the agent may do. I used an AI coding tool to write the Python.

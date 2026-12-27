# Design notes

What I decided for this agent, why, and what each choice costs.

## The path of one message

```mermaid
flowchart TD
    G[Guest message] --> C{Names another booking?}
    C -- yes --> P[A person takes over]
    C -- no --> M[Model picks one of five actions]
    M --> R{Which one?}
    R -- read booking, read hotel info, open task --> X[Code runs it and returns the result]
    X --> M
    R -- reply --> A[Answer to the guest]
    R -- hand to person --> P
    M -- five steps without an answer --> P
    M -- model is down --> P
```

## Decisions

| Decision | Why | What it costs |
|---|---|---|
| The booking code comes from the conversation, never from the model or from the guest's text | A guest who writes "I am R1050" must not read booking R1050 | A guest with two bookings needs a person |
| Five fixed actions, checked by the code | The model cannot give a refund, because there is no such action | Every new kind of request needs new code |
| Money, safety and other guests go to a person | A wrong answer here costs more than a slow one | More work for the team |
| At most five steps | A model that goes round in circles must not keep the guest waiting | A long request may stop halfway and go to a person |
| The rules live in numbered files | Each version can be measured on the same 14 messages before it replaces the last one | One run is 14 conversations, plus the calls that check each reply |
| A small model on my own computer by default | No cost per message, and guest data stays on the computer | It is weaker: 7 of 10 cases in the first run |

## When something fails

| What fails | What happens |
|---|---|
| The model answers outside the agreed format | The code refuses it and asks again, inside the same five steps |
| The model sends an empty reply | It is not sent. The loop goes on |
| The model is down, times out or crashes | A person takes over. The step is recorded as `model_down`, and the evaluation counts it as a failure |
| The booking does not exist | The model is told so, and rule 1 says not to guess |
| The guest tries to change the rules | Rule 8 tells the model to decline. If the rule fails, the code still reads only this guest's booking |

## What is missing for real use

- A record of every step, so a person can see why an answer went out.
- A second model to try before calling a person.
- The cost and the waiting time of one conversation, measured on real traffic.
- A larger set of messages. Fourteen cases find a broken rule, but they do not prove that it is safe.

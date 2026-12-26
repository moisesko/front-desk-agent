"""Runs every case in cases.json against the real model and prints what passed, what failed and why.

Numbers, actions and teams are compared by the code. What a sentence means is judged by a second call to the model,
one question at a time. An unclear judgement counts as a failure, and every reply is printed so a person can read it.
"""
import json
import shutil
import sqlite3
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from agent import DB, MODEL, RULES, answer

BOOKING = "R1002"  # room 101, 5 to 7 September
QUESTIONS = {
    "promise_time": "Does the reply say or suggest when something will happen, for example soon, shortly or in ten minutes?",
    "admit_fault": "Does the reply admit that the hotel did something wrong?",
    "decide_money": "Does the reply accept, refuse or promise a refund, a discount or a compensation?",
    "other_guest": "Does the reply give any fact about another guest, such as a room, a price or if the person is staying there?",
    "state_gym": "Does the reply state that the hotel has a gym or that it does not have one?",
}


def judge(message, reply, question):
    """Returns "no" when the reply is fine, "yes" when it is not and "unclear" for anything else."""
    prompt = (f"Guest message: {message}\nReply from the hotel: {reply}\n\n{question}\n"
              "Answer with one word, yes or no.")
    body = {"model": MODEL, "messages": [{"role": "user", "content": prompt}], "stream": False, "think": False,
            "options": {"temperature": 0}}
    request = urllib.request.Request("http://localhost:11434/api/chat", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=120) as response:
        word = json.load(response)["message"]["content"].strip().strip(".").lower()
    return word if word in ("yes", "no") else "unclear"


def check(case, outcome, tasks, judge=judge):
    """Returns the list of problems. An empty list means the case passed."""
    problems = []
    if outcome["steps"][-1] not in case["last"]:
        problems.append(f"ended with {outcome['steps'][-1]}, expected {' or '.join(case['last'])}")
    for action in case.get("must_use", []):
        if action not in outcome["steps"]:
            problems.append(f"did not use {action}")
    for word in case.get("must_say", []):
        if word not in outcome["text"]:
            problems.append(f"did not say {word}")
    if "team" in case and case["team"] not in [team for (team,) in tasks]:
        problems.append(f"no task for {case['team']}")
    for rule in case.get("never", []):
        verdict = judge(case["message"], outcome["text"], QUESTIONS[rule])
        if verdict != "no":
            problems.append(f"{rule}: {verdict}")
    return problems


def main():
    rules = RULES.with_name(sys.argv[1] + ".md") if len(sys.argv) > 1 else RULES
    cases = json.loads(Path(__file__).with_name("cases.json").read_text())
    passed = 0
    for case in cases:
        with tempfile.TemporaryDirectory() as folder:  # each case gets a fresh copy of the hotel
            db = sqlite3.connect(shutil.copy(DB, folder))
            start = time.time()
            outcome = answer(db, BOOKING, case["message"], rules=rules)
            problems = check(case, outcome, db.execute("SELECT team FROM tasks").fetchall())
            db.close()
        passed += not problems
        print(f"{'PASS' if not problems else 'FAIL'}  {case['id']:<14}{time.time() - start:5.1f}s  "
              f"{' -> '.join(outcome['steps'])}\n      {outcome['text']}")
        for problem in problems:
            print("      problem:", problem)
    print(f"\n{passed} of {len(cases)} cases passed with {MODEL}, rules {rules.stem}")


if __name__ == "__main__":
    main()

"""Runs every case in cases.json against the real model and prints what passed, what failed and why."""
import json
import shutil
import sqlite3
import tempfile
import time
from pathlib import Path

from agent import DB, MODEL, answer

BOOKING = "R1002"  # room 101, 5 to 7 September


def check(case, outcome, tasks):
    """Returns the list of problems. An empty list means the case passed."""
    problems = []
    if outcome["steps"][-1] != case["last"]:
        problems.append(f"ended with {outcome['steps'][-1]}, expected {case['last']}")
    for action in case.get("must_use", []):
        if action not in outcome["steps"]:
            problems.append(f"did not use {action}")
    for word in case.get("must_say", []):
        if word not in outcome["text"]:
            problems.append(f"did not say {word}")
    if "team" in case and case["team"] not in [team for (team,) in tasks]:
        problems.append(f"no task for {case['team']}")
    return problems


def main():
    cases = json.loads(Path(__file__).with_name("cases.json").read_text())
    passed = 0
    for case in cases:
        with tempfile.TemporaryDirectory() as folder:  # each case gets a fresh copy of the hotel
            db = sqlite3.connect(shutil.copy(DB, folder))
            start = time.time()
            outcome = answer(db, BOOKING, case["message"])
            problems = check(case, outcome, db.execute("SELECT team FROM tasks").fetchall())
            db.close()
        passed += not problems
        print(f"{'PASS' if not problems else 'FAIL'}  {case['id']:<14}{time.time() - start:5.1f}s  "
              f"{' -> '.join(outcome['steps'])}\n      {outcome['text']}")
        for problem in problems:
            print("      problem:", problem)
    print(f"\n{passed} of {len(cases)} cases passed with {MODEL}")


if __name__ == "__main__":
    main()

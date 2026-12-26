"""Tests for the limits in the code. They use a scripted model, so they run in a second and need no AI."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from agent import MAX_STEPS, answer, read_step
from make_data import build


def script(*steps):
    """A fake model that returns the given actions in order and keeps what it was shown."""
    queue, seen = list(steps), []

    def ask(messages):
        seen.append(messages[-1]["content"])
        return queue.pop(0) if len(queue) > 1 else queue[0]

    return ask, seen


def step(action, text="", team="none"):
    return {"action": action, "team": team, "text": text}


class Limits(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        path = Path(self.folder.name) / "hotel.db"
        build(path)
        self.db = sqlite3.connect(path)

    def tearDown(self):
        self.db.close()
        self.folder.cleanup()

    def test_only_reads_the_booking_of_this_guest(self):
        ask, seen = script(step("look_up_booking", "R1050"), step("reply", "ok"))
        answer(self.db, "R1002", "Which room is booking R1050 in?", ask)
        self.assertIn("Room 101", seen[1])  # R1002 is in room 101, even though the model asked for R1050

    def test_unknown_booking_does_not_break(self):
        ask, seen = script(step("look_up_booking"), step("reply", "ok"))
        answer(self.db, "R9999", "Hi", ask)
        self.assertIn("No booking found", seen[1])

    def test_never_leaves_the_guest_without_an_answer(self):
        ask, _ = script(step("hotel_info"))  # a model that never replies
        outcome = answer(self.db, "R1002", "Hi", ask)
        self.assertEqual(outcome["steps"], ["hotel_info"] * MAX_STEPS + ["hand_to_person"])
        self.assertTrue(outcome["text"])

    def test_task_needs_a_team(self):
        ask, _ = script(step("open_task", "towels"), step("open_task", "towels", "housekeeping"), step("reply", "ok"))
        answer(self.db, "R1002", "No towels", ask)
        self.assertEqual(self.db.execute("SELECT reservation, team FROM tasks").fetchall(), [("R1002", "housekeeping")])

    def test_refuses_an_answer_outside_the_format(self):
        self.assertEqual(read_step('Sure! {"action": "reply", "text": "Hi"}')["action"], "reply")
        for raw in ("Hello!", '{"action": "give_refund"}', '{"action": "open_task", "team": "spa"}', '{"text": "Hi"}', "{broken}"):
            self.assertEqual(read_step(raw)["action"], "invalid", raw)

    def test_empty_reply_is_not_sent(self):
        ask, _ = script(step("reply", " "), step("reply", "Breakfast starts at 7."))
        self.assertEqual(answer(self.db, "R1002", "Breakfast?", ask)["text"], "Breakfast starts at 7.")


if __name__ == "__main__":
    unittest.main()

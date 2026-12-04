import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import away

ENCODING = "utf-8"


class HookTest(unittest.TestCase):
    def test_present_user_lets_everything_through(self):
        self.assertEqual(away.hook_answer({"hook_event_name": "PreToolUse"}, False), {})
        self.assertEqual(away.hook_answer({"hook_event_name": "Stop"}, False), {})

    def test_question_tool_is_denied(self):
        found = away.hook_answer({"hook_event_name": "PreToolUse", "tool_name": "AskUserQuestion"}, True)
        self.assertEqual(found["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertIn("away", found["hookSpecificOutput"]["permissionDecisionReason"])

    def test_stop_on_question_is_blocked_once(self):
        data = {"hook_event_name": "Stop", "last_assistant_message": "Je continue ?"}
        self.assertEqual(away.hook_answer(data, True)["decision"], "block")
        self.assertEqual(away.hook_answer({**data, "stop_hook_active": True}, True), {})

    def test_stop_without_question_passes(self):
        data = {"hook_event_name": "Stop", "last_assistant_message": "Done and pushed."}
        self.assertEqual(away.hook_answer(data, True), {})

    def test_stop_without_message_is_blocked(self):
        self.assertEqual(away.hook_answer({"hook_event_name": "Stop"}, True)["decision"], "block")

    def test_other_events_and_bad_input_pass(self):
        self.assertEqual(away.hook_answer({"hook_event_name": "SessionStart"}, True), {})
        self.assertEqual(away.hook_answer([1], True), {})


class FileTest(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
        patch = mock.patch.object(away, "away_file", return_value=self.home / ".ia" / "away.md")
        patch.start()
        self.addCleanup(patch.stop)

    def run_main(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            away.main(list(argv))
        return out.getvalue()

    def test_choice_lands_before_waiting_section(self):
        text = away.add_line(away.start_text("t", ""), away.CHOICES, "p | q | a")
        self.assertLess(text.index("- p | q | a"), text.index(away.WAITING))
        text = away.add_line(text, away.WAITING, "p | licence | parked")
        self.assertTrue(text.endswith("- p | licence | parked\n"))

    def test_full_cycle_keeps_the_log(self):
        self.assertIn("present", self.run_main("status"))
        self.assertIn("away from now", self.run_main("on", "lunch"))
        self.assertIn("already away", self.run_main("on"))
        self.assertIn("away", self.run_main("status"))
        self.run_main("log", "shop | which port | 8080")
        self.run_main("wait", "shop | licence | README left")
        out = self.run_main("off")
        self.assertIn("- ", out)
        self.assertIn("which port", out)
        self.assertFalse((self.home / ".ia" / "away.md").exists())
        kept = list((self.home / ".ia" / "away-done").glob("away-*.md"))
        self.assertEqual(len(kept), 1)
        self.assertIn("licence", kept[0].read_text(encoding=ENCODING))
        self.assertIn("not away", self.run_main("off"))
        self.assertIn("not away", self.run_main("log", "x"))


if __name__ == "__main__":
    unittest.main()

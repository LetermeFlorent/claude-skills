import datetime
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS / "lib"))

from status import classify, repeated_command

NOW = datetime.datetime(2026, 12, 4, 12, 0, tzinfo=datetime.timezone.utc)
ENCODING = "utf-8"
TIMEOUT = 60


def stamp(minutes_ago):
    return (NOW - datetime.timedelta(minutes=minutes_ago)).isoformat().replace("+00:00", "Z")


class ClassifyTest(unittest.TestCase):
    def test_recent_activity_is_ok(self):
        self.assertEqual(classify({"last": stamp(2)}, NOW, 10), ("ok", "active 2 min ago"))

    def test_long_silence_is_stuck_with_pending_call(self):
        data = {"last": stamp(15), "open": {"a": f"{stamp(15)} Bash npm run dev"}}
        state, detail = classify(data, NOW, 10)
        self.assertEqual(state, "STUCK")
        self.assertIn("idle 15 min", detail)
        self.assertIn("Bash npm run dev", detail)

    def test_waiting_on_own_subagent_is_ok(self):
        data = {"last": stamp(40), "open": {"a": f"{stamp(40)} Agent build the page"}}
        self.assertEqual(classify(data, NOW, 10)[0], "ok")

    def test_same_command_three_times_is_a_loop(self):
        commands = [f"{stamp(i)} npm test" for i in range(3)] + [f"{stamp(1)} ls"]
        self.assertEqual(repeated_command(commands), ("npm test", 3))
        self.assertEqual(classify({"last": stamp(1), "commands": commands}, NOW, 10)[0], "LOOP")

    def test_old_repeats_outside_the_window_are_ignored(self):
        commands = [f"{stamp(9)} npm test"] * 3 + [f"{stamp(i)} step {i}" for i in range(6)]
        self.assertIsNone(repeated_command(commands))

    def test_no_activity_yet_is_ok(self):
        self.assertEqual(classify({}, NOW, 10)[0], "ok")


class ScriptTest(unittest.TestCase):
    def setUp(self):
        self.config = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.config)
        self.folder = self.config / "projects" / "p" / "s1" / "subagents"
        self.folder.mkdir(parents=True)

    def agent(self, agent_id, finished, entries):
        meta = {"description": f"task {agent_id}", "finished": finished}
        (self.folder / f"agent-{agent_id}.meta.json").write_text(json.dumps(meta), encoding=ENCODING)
        lines = "".join(json.dumps(entry) + "\n" for entry in entries)
        (self.folder / f"agent-{agent_id}.jsonl").write_text(lines, encoding=ENCODING)

    def run_watch(self):
        command = [sys.executable, "-I", str(SCRIPTS / "watch.py"), "--wait", "0", "--session", "s1",
                   "--config", str(self.config)]
        return subprocess.run(command, capture_output=True, text=True, timeout=TIMEOUT).stdout

    def test_stuck_agent_is_flagged_and_finished_one_skipped(self):
        old = "2020-01-01T00:00:00Z"
        call = {"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": "sleep 9999"}}
        self.agent("a1", False, [{"type": "user", "timestamp": old, "message": {"content": "go"}},
                                 {"type": "assistant", "timestamp": old, "message": {"content": [call]}}])
        self.agent("a2", True, [{"type": "user", "timestamp": old, "message": {"content": "go"}}])
        out = self.run_watch()
        self.assertIn("STUCK a1 | task a1 |", out)
        self.assertIn("Bash sleep 9999", out)
        self.assertNotIn("a2", out.split("running:")[0])
        self.assertIn("running: 1, flagged: 1, done: 1", out)
        self.assertIn("next: start the watch again", out)

    def test_nothing_running_says_so(self):
        self.agent("a2", True, [])
        self.assertIn("next: none, no subagent running", self.run_watch())


if __name__ == "__main__":
    unittest.main()

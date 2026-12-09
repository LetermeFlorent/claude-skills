import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path[:0] = [str(SCRIPTS / folder) for folder in ("lib", "box")]

import box

GUARD = SCRIPTS / "guard.py"
RUN_TIMEOUT = 60
LINE = re.compile(r"^resource-guard: ram (\d+\.\d GB free|unknown), cpu (\d+ %|unknown), "
                  r"disk (\d+ % busy|unknown), \S+ (\d+ GB free|unknown): (ok|wait \(.+\))$")

RUN = '"/x/limited-run/scripts/run.py"'
BOX_ALLOWED = (
    "ls -la", "git status", "sed -n 1,5p a", "python3 --version", 'git commit -m "npm test; make"',
    "cat <<'EOF' > a\nnpm test\nEOF", "ls # npm test", "ollama list",
    "node -v", "ffmpeg -version 2>/dev/null | head -1", "cargo fmt --all -- --check 2>&1 | head -5",
    "which ffmpeg node",
    "python3 -c 'print(1)'", "python3 -I /x/tools/inject.py SessionStart", "node a.js",
    "python3 -I /x/resource-guard/scripts/guard.py check", f"python3 -I {RUN} list",
    "taskset -c 0,1 prlimit --as=2147483648 nice -n 10 make -j2",
    "NODE_OPTIONS=--max-old-space-size=1536 taskset -c 0,1 npm test",
    f"taskset -c 0,1 python3 -I {RUN} start --name t -- pytest -x",
    "ulimit -v 2000000; taskset -c 0,1 python3 x.py", "taskset -c 0,1 bash -c 'ulimit -v 200000 && cargo build'",
    "taskset -c 0,1 prlimit --as=2000000000 bash -lc 'npm ci && npm test'",
    "taskset -c 0,1 prlimit --as=2000000000 llama-cli --device Vulkan0 -ngl 10 -m m.gguf",
    "HIP_VISIBLE_DEVICES=0 GPU_MAX_HEAP_SIZE=50 taskset -c 0,1 prlimit --as=4000000000 python3 -c 'import torch'",
    "HIP_VISIBLE_DEVICES=0 OLLAMA_GPU_OVERHEAD=268435456 taskset -c 0,1 prlimit --as=4000000000 ollama serve",
)
BOX_BLOCKED = (
    ("npm test", "RAM / CPU"), ("python3 -m pytest", "RAM / CPU"), ("node server.js", "RAM / CPU"),
    ("echo # it's\nnpm test", "RAM / CPU"),
    ("S=/x/browser-bidi/scripts; python3 -I $S/launch.py --url x", "RAM / CPU"),
    ("cargo build", "RAM / CPU"),
    ("taskset -c 0-4095 prlimit --as=2147483648 make", "CPU"), ("timeout 60 make", "RAM / CPU"),
    (f"taskset -c 0,1 python3 -I {RUN} start --ram-mb 0 -- pytest -x", "RAM"),
    ("cd a && taskset -c 0,1 prlimit --as=2000000000 true && npm test", "RAM / CPU"),
    ("taskset -c 0,1 prlimit --as=2000000000 llama-cli -m m.gguf", "GPU"),
    ("taskset -c 0,1 prlimit --as=4000000000 python3 -c 'import torch'", "GPU"),
    ("HIP_VISIBLE_DEVICES=0 GPU_MAX_HEAP_SIZE=100 taskset -c 0,1 prlimit --as=4000000000 blender -b", "GPU"),
    ("ollama serve", "RAM / CPU / GPU"),
)
HOST_ALLOWED = ("npm test", "clm-box ls", "clm-box taskset -c 0,1 prlimit --as=2000000000 make")
HOST_BLOCKED = ("clm-box npm test", "timeout 60 clm-box sh -c 'ls; make'",
                "taskset -c 0,1 prlimit --as=2000000000 clm-box make")


class BoxTest(unittest.TestCase):
    def test_box_needs_caps_on_real_work(self):
        for command in BOX_ALLOWED:
            self.assertIsNone(box.review(command, True)[0], command)
        for command, missing in BOX_BLOCKED:
            self.assertIn(f"has no {missing} cap", box.review(command, True)[0] or "", command)

    def test_host_only_checks_what_enters_the_box(self):
        for command in HOST_ALLOWED:
            self.assertIsNone(box.review(command, False)[0], command)
        for command in HOST_BLOCKED:
            self.assertIn("`clm-box ", box.review(command, False)[0] or "", command)

    def test_kinds_drive_the_wait(self):
        self.assertEqual(box.review("ls", True)[1], set())
        self.assertEqual(box.review("clm-box taskset -c 0,1 prlimit --as=9 make", False)[1], {"heavy"})
        self.assertEqual(box.review(BOX_ALLOWED[-1], True)[1], {"heavy", "gpu"})


class SmokeTest(unittest.TestCase):
    def run_guard(self, arguments, given="", env=None):
        return subprocess.run([sys.executable, "-I", str(GUARD), *arguments], input=given, capture_output=True,
                              text=True, timeout=RUN_TIMEOUT, env=env)

    def test_real_check(self):
        done = self.run_guard(["check"])
        self.assertIn(done.returncode, (0, 1), done.stderr)
        self.assertRegex(done.stdout.splitlines()[0], LINE)

    def test_hook_lets_light_and_unreadable_calls_through_silently(self):
        for given in ('{"tool_name": "Bash", "tool_input": {"command": "git status"}}', "not json", ""):
            done = self.run_guard(["hook"], given)
            self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""), given)

    def test_hook_never_makes_box_commands_wait(self):
        full = dict(os.environ, RESOURCE_GUARD_RAM_GB="100000", RESOURCE_GUARD_TIMEOUT="30")
        given = json.dumps({"tool_name": "Bash", "tool_input": {"command": HOST_ALLOWED[-1]}})
        done = self.run_guard(["hook"], given, full)
        self.assertEqual((done.returncode, done.stderr), (0, ""))


if __name__ == "__main__":
    unittest.main()

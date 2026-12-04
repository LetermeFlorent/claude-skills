import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS / "lib"))
sys.path.insert(0, str(SCRIPTS))

import repo
from ia import ai_paths, kept_path
from push import visibility_problems

ROOT = Path(tempfile.gettempdir()) / "work"

class VisibilityTest(unittest.TestCase):
    def test_private_repository_with_pending_ia_files_is_refused(self):
        self.assertEqual(len(visibility_problems("PRIVATE", [{"path": ".ia/plan.md"}], [])), 1)
        self.assertEqual(visibility_problems("INTERNAL", [], [".ia/plan.md"]), [])

    def test_public_or_unknown_repository_never_gets_ai_files(self):
        for seen in ("PUBLIC", None):
            self.assertEqual(len(visibility_problems(seen, [{"path": ".ia/x.md"}], [".ia/x.md"])), 1)
            self.assertEqual(visibility_problems(seen, [{"path": ".ia/x.md"}], []), [])

    def test_ai_files_are_found_at_any_depth(self):
        found = ai_paths(["src/a.py", ".ia/plan.md", "app/.claude/settings.json", "CLAUDE.md", "docs/AGENTS.md",
                          ".github/copilot-instructions.md", ".aider.conf.yml", "src/claude.py"])
        self.assertEqual(found, [".ia/plan.md", "app/.claude/settings.json", "CLAUDE.md", "docs/AGENTS.md",
                                 ".github/copilot-instructions.md", ".aider.conf.yml"])

    def test_worktrees_and_folder_entries_stay_out_of_ia(self):
        self.assertTrue(kept_path(".ia/drive/plan.md"))
        self.assertFalse(kept_path(".ia/worktrees/feature/src/a.py"))
        self.assertFalse(kept_path(".ia/worktrees/feature/"))

    def test_remote_name_comes_from_https_and_ssh_urls(self):
        urls = ("https://github.com/someone/repo.git", "git@github.com:someone/repo",
                "https://github.com/someone/repo/")
        for url in urls:
            with mock.patch.object(repo, "read", return_value=url):
                found = repo.remote(ROOT)
            self.assertEqual((found["owner"], found["name"]), ("someone", "repo"))



if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import repo_scan  # noqa: E402


def git(cwd: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(cwd), *args],
        check=True,
        capture_output=True,
        text=True,
    )


class RepoScanTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.remote = self.base / "remote.git"
        subprocess.run(["git", "init", "--bare", str(self.remote)], check=True, capture_output=True)
        self.repo = self.base / "repo"
        subprocess.run(["git", "init", "-b", "main", str(self.repo)], check=True, capture_output=True)
        git(self.repo, "config", "user.email", "test@example.com")
        git(self.repo, "config", "user.name", "Test")
        (self.repo / "README.md").write_text("# Test\n", encoding="utf-8")
        git(self.repo, "add", "README.md")
        git(self.repo, "commit", "-m", "init")
        git(self.repo, "remote", "add", "origin", str(self.remote))
        git(self.repo, "push", "-u", "origin", "main")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_describe_sync_and_stash(self) -> None:
        info = repo_scan.describe(self.repo)
        self.assertEqual(info["upstream"], "origin/main")
        self.assertEqual(info["ahead"], 0)
        self.assertEqual(info["behind"], 0)
        self.assertEqual(info["stash"], 0)

        (self.repo / "README.md").write_text("# Test\nlocal\n", encoding="utf-8")
        git(self.repo, "add", "README.md")
        git(self.repo, "commit", "-m", "local")
        info = repo_scan.describe(self.repo)
        self.assertEqual(info["ahead"], 1)
        self.assertEqual(info["behind"], 0)

        (self.repo / "README.md").write_text("# Test\nwip\n", encoding="utf-8")
        git(self.repo, "stash", "push", "-u", "-m", "wip")
        self.assertEqual(repo_scan.describe(self.repo)["stash"], 1)

        other = self.base / "other"
        subprocess.run(["git", "clone", "--branch", "main", str(self.remote), str(other)], check=True, capture_output=True)
        git(other, "config", "user.email", "test@example.com")
        git(other, "config", "user.name", "Test")
        (other / "remote.txt").write_text("remote\n", encoding="utf-8")
        git(other, "add", "remote.txt")
        git(other, "commit", "-m", "remote")
        git(other, "push")
        git(self.repo, "fetch", "origin")
        info = repo_scan.describe(self.repo)
        self.assertEqual(info["ahead"], 1)
        self.assertEqual(info["behind"], 1)

    def test_audit_flags_tracked_env(self) -> None:
        (self.repo / ".env").write_text("TOKEN=real-secret\n", encoding="utf-8")
        (self.repo / ".env.example").write_text("TOKEN=replace-me\n", encoding="utf-8")
        git(self.repo, "add", ".env", ".env.example")
        git(self.repo, "commit", "-m", "env")
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "repo_scan.py"), "--json", "audit", str(self.repo)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertIn(".env", report["credentials"])
        self.assertTrue(report["has_env_example"])

        git(self.repo, "rm", "--cached", ".env")
        git(self.repo, "commit", "-m", "untrack env")
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "repo_scan.py"), "--json", "audit", str(self.repo)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()

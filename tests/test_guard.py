"""Tests for plugins/flow/hooks/guard.py. Run: python3 -m unittest discover -s tests -v"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

GUARD = os.path.join(os.path.dirname(__file__), "..", "plugins", "flow", "hooks", "guard.py")

# Assembled at runtime so this file never contains a string that looks like a real credential.
FAKE_AWS_KEY = "AKIA" + "ABCDEFGHIJKLMNOP"
FAKE_GITHUB_TOKEN = "ghp_" + "a1B2" * 9
FAKE_PRIVATE_KEY = "-----BEGIN RSA " + "PRIVATE KEY-----"


def run_guard(command, cwd=None, tool="Bash", env=None):
    payload = {"tool_name": tool, "tool_input": {"command": command}, "cwd": cwd or os.getcwd()}
    proc = subprocess.run(
        [sys.executable, GUARD],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env={**os.environ, **(env or {})},
    )
    return proc.returncode, proc.stderr


def git(cwd, *args):
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", *args],
        cwd=cwd, check=True, capture_output=True,
    )


class RepoCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = self._tmp.name
        git(self.repo, "init", "-q")
        self.write("README.md", "hello\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "init")

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, name, content):
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(content)


class CommitSecrets(RepoCase):
    def test_allows_clean_commit(self):
        self.write("app.py", "print('hi')\n")
        git(self.repo, "add", ".")
        code, _ = run_guard("git commit -m 'add app'", self.repo)
        self.assertEqual(code, 0)

    def test_blocks_staged_aws_key(self):
        self.write("config.py", f"KEY = '{FAKE_AWS_KEY}'\n")
        git(self.repo, "add", ".")
        code, err = run_guard("git commit -m 'add config'", self.repo)
        self.assertEqual(code, 2)
        self.assertIn("AWS access key ID", err)

    def test_blocks_staged_github_token_and_private_key(self):
        self.write("secrets.txt", f"{FAKE_GITHUB_TOKEN}\n{FAKE_PRIVATE_KEY}\n")
        git(self.repo, "add", ".")
        code, err = run_guard("git commit -m x", self.repo)
        self.assertEqual(code, 2)
        self.assertIn("GitHub token", err)
        self.assertIn("private key", err)

    def test_unstaged_secret_does_not_block_plain_commit(self):
        self.write("README.md", f"hello\n{FAKE_AWS_KEY}\n")
        code, _ = run_guard("git commit -m x", self.repo)
        self.assertEqual(code, 0)

    def test_commit_dash_a_scans_unstaged_tracked_changes(self):
        self.write("README.md", f"hello\n{FAKE_AWS_KEY}\n")
        code, _ = run_guard("git commit -am x", self.repo)
        self.assertEqual(code, 2)

    def test_removing_a_secret_is_allowed(self):
        self.write("old.txt", f"{FAKE_AWS_KEY}\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "oops")
        self.write("old.txt", "clean\n")
        git(self.repo, "add", ".")
        code, _ = run_guard("git commit -m 'remove key'", self.repo)
        self.assertEqual(code, 0)

    def test_blocks_in_chained_command(self):
        self.write("config.py", f"KEY = '{FAKE_AWS_KEY}'\n")
        git(self.repo, "add", ".")
        code, _ = run_guard("echo ok && git commit -m x", self.repo)
        self.assertEqual(code, 2)

    def test_git_dash_C_uses_that_directory(self):
        self.write("config.py", f"KEY = '{FAKE_AWS_KEY}'\n")
        git(self.repo, "add", ".")
        code, _ = run_guard(f"git -C {self.repo} commit -m x", tempfile.gettempdir())
        self.assertEqual(code, 2)

    def test_disabled_by_env(self):
        self.write("config.py", f"KEY = '{FAKE_AWS_KEY}'\n")
        git(self.repo, "add", ".")
        code, _ = run_guard("git commit -m x", self.repo, env={"FLOW_GUARD": "off"})
        self.assertEqual(code, 0)


class ForcePush(unittest.TestCase):
    def test_blocks(self):
        for cmd in [
            "git push --force origin main",
            "git push -f origin master",
            "git push origin main --force-with-lease",
            "git push origin +main",
            "git push origin HEAD:main -f",
            "git push -uf origin refs/heads/main",
            "sudo git push --force origin main",
        ]:
            with self.subTest(cmd=cmd):
                self.assertEqual(run_guard(cmd)[0], 2)

    def test_allows(self):
        for cmd in [
            "git push origin main",
            "git push --force origin feat/x",
            "git push -u origin feat/main-menu",
            "git push",
            "git push --force-with-lease origin fix/maintenance",
        ]:
            with self.subTest(cmd=cmd):
                self.assertEqual(run_guard(cmd)[0], 0)


class RecursiveDelete(unittest.TestCase):
    def test_blocks(self):
        for cmd in ["rm -rf /", "rm -rf ~", "rm -fr ~/", "rm -r --force $HOME", "sudo rm -rf /*", "cd /tmp && rm -Rf ~/*"]:
            with self.subTest(cmd=cmd):
                self.assertEqual(run_guard(cmd)[0], 2)

    def test_allows(self):
        for cmd in ["rm -rf node_modules", "rm -rf ./build", "rm -rf ~/project/dist", "rm /tmp/x", "rm -f ~"]:
            with self.subTest(cmd=cmd):
                self.assertEqual(run_guard(cmd)[0], 0)


class FailOpen(unittest.TestCase):
    def test_other_tools_ignored(self):
        self.assertEqual(run_guard("rm -rf /", tool="Read")[0], 0)

    def test_garbage_input_allows(self):
        proc = subprocess.run([sys.executable, GUARD], input="not json", capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0)

    def test_unbalanced_quotes_allows(self):
        self.assertEqual(run_guard("echo 'unterminated")[0], 0)

    def test_commit_outside_repo_allows(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run_guard("git commit -m x", d)[0], 0)


if __name__ == "__main__":
    unittest.main()

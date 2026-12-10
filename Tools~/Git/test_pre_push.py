"""Runs the pre-push hook the way git does. python3 Tools~/Git/test_pre_push.py"""
import pathlib
import subprocess
import sys
import unittest

HOOK = pathlib.Path(__file__).parent / "hooks" / "pre-push"
SHA = "a" * 40
ZERO = "0" * 40


def push(remote_ref, local_sha=SHA):
    line = f"refs/heads/x {local_sha} {remote_ref} {ZERO}\n"
    return subprocess.run([sys.executable, str(HOOK)], input=line, text=True, capture_output=True).returncode


class PrePush(unittest.TestCase):
    def test_main_refused(self):
        self.assertEqual(push("refs/heads/main"), 1)
        self.assertEqual(push("refs/heads/master"), 1)

    def test_issue_branch_allowed(self):
        self.assertEqual(push("refs/heads/1-workflow-foundation"), 0)
        self.assertEqual(push("refs/heads/42-a"), 0)

    def test_branch_without_issue_refused(self):
        for name in ("feature-x", "1_workflow", "1-Workflow", "wip"):
            self.assertEqual(push("refs/heads/" + name), 1, name)

    def test_delete_and_tags_allowed(self):
        self.assertEqual(push("refs/heads/feature-x", ZERO), 0)
        self.assertEqual(push("refs/tags/v1.0"), 0)


if __name__ == "__main__":
    unittest.main()

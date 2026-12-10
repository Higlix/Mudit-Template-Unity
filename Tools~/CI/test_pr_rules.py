"""Tests for the PR rules. python3 Tools~/CI/test_pr_rules.py"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from pr_rules import problems  # noqa: E402


class PrRules(unittest.TestCase):
    def test_issue_branch_closing_its_issue_passes(self):
        self.assertEqual(problems("5-ci", "Closes #5\n\nMore."), [])
        self.assertEqual(problems("12-docs", "This fixes #12."), [])
        self.assertEqual(problems("3-tests", "resolves #3"), [])

    def test_bad_branch_names(self):
        for b in ("main", "feature-x", "5_ci", "5-CI", ""):
            self.assertEqual(len(problems(b, "Closes #5")), 1, b)

    def test_body_must_close_the_branch_issue(self):
        self.assertEqual(len(problems("5-ci", "")), 1)
        self.assertEqual(len(problems("5-ci", "Closes #6")), 1, "a different issue")
        self.assertEqual(len(problems("5-ci", "Closes #55")), 1, "a longer number")
        self.assertEqual(len(problems("5-ci", "See #5")), 1, "a mention doesn't close it")


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""The PR rules from AGENTS.md, checked by CI. Reads BRANCH and PR_BODY from the environment.

    BRANCH=42-wall-attack PR_BODY="Closes #42" python3 Tools~/CI/pr_rules.py

- The branch is <issue#>-<slug> (lowercase), like the pre-push hook wants.
- The PR body closes that same issue: "Closes #42" (Fixes/Resolves work too, any case).
"""
import os
import re
import sys

BRANCH = re.compile(r"^([0-9]+)-[a-z0-9][a-z0-9-]*$")


def problems(branch, body):
    m = BRANCH.match(branch or "")
    if not m:
        return [f"branch '{branch}' should be <issue#>-<slug>, e.g. 42-zombie-wall-attack"]
    issue = m.group(1)
    if not re.search(rf"\b(close[sd]?|fix(e[sd])?|resolve[sd]?)\s+#{issue}\b", body or "", re.I):
        return [f"the PR description should say 'Closes #{issue}' (the issue in the branch name)"]
    return []


if __name__ == "__main__":
    found = problems(os.environ.get("BRANCH", ""), os.environ.get("PR_BODY", ""))
    for p in found:
        print("pr rules: " + p, file=sys.stderr)
    print(f"pr rules: {'failed' if found else 'ok'}")
    sys.exit(1 if found else 0)

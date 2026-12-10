---
summary: The template follows the same workflow as the games (issue, branch, PR, ask before merging, rebase merge), with CI for the PR rules and the docs check only.
---

# 0002: The same workflow as the games

**Decided 2026-12-10, with the owner.** See UnlandSnow's decision 0002 for the full reasoning.

- **Issue → branch `<issue#>-<slug>` → PR with `Closes #N`.** The pre-push hook and CI enforce it.
- **Merging needs the owner's yes, every time.** Then rebase and merge, or squash if the rebase isn't clean. Merge commits are off in the repo settings, and branches are deleted on merge.
- **Docs and tests travel with code**, in the same PR.
- **CI is light:** PR rules, tooling tests and the docs check, on GitHub's hosted runners (the repo is public, see [Tooling](../code/Tooling.md)). There's no Unity job, because the games' CI compiles and runs the template.

---
summary: Why the template keeps its own docs (in Documentation~/, shipped with the package) and its own copy of the tooling (in Tools~/), and how game agents reach them.
---

# 0001: The template documents itself, inside the package

**Decided 2026-12-10, with the owner.** This is UnlandSnow decision 0003, option A.

## Context

Games use this package from Unity's package cache, `Library/PackageCache/com.mudit.core@*/`. Agents working on a game need to know what the template does without guessing from its code, and the game's docs shouldn't copy the template's, since copies go stale.

## Decision

- **The template documents itself, the same way the games do:** one `code/` page per system with a Files table, plus guides and decisions. The docs ship with the package, so a game agent reads them from the package cache at the exact version the game uses.
- **Folders end in `~`:**
  - **`Documentation~/`, not `docs/`.** Unity ignores folders ending in `~`, and `Documentation~` is the UPM convention for package docs.
  - **`Tools~/`, not `Tools/`,** so that Unity never imports the Python scripts.
- **The tooling is copied, not shared.** `docs.py`, the hook and the PR rules are copies of UnlandSnow's, with the paths in one block. Two small copies are simpler than a third repo or a submodule. Fix both copies when you fix one.

## Consequences

- A template change updates its own page in the same PR, just like a game change does.
- Game docs link to template pages instead of explaining the template.

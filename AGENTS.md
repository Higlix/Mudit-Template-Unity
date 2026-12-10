# AGENTS.md

These are the working rules for any AI agent, or person, changing this repo. They are not tied to any model or tool. `CLAUDE.md` only points here, and other tools read this file directly.

## What this is

**Mudit Core (`com.mudit.core`)** is a Unity package: the owner's template for games. It provides:
- a VContainer boot sequence and root services
- UI views managed per scene
- scene loading with a loading screen
- saves and save slots
- audio
- optional ads, analytics and payments

The stack is UniTask, VContainer and MessagePipe, with Unity 2022.3 or newer. Games install it from git: see `Documentation~/guides/setup.md`.

**Games depend on it.** Unland Snow (github.com/Higlix/UnlandSnow) is the main one. A change here reaches every game on its next package update, so:
- Keep changes backward compatible, or say plainly in the PR what breaks.
- Bump `version` in `package.json` when a change should reach games.
- Game-specific code never belongs here.

## First-time setup

```sh
git config core.hooksPath Tools~/Git/hooks   # once per clone: turns on the branch rules
```

## Workflow: the hard rules

1. **Issue first.** Every change starts from a GitHub issue that says what, why, and what "done" means. Templates are in `.github/ISSUE_TEMPLATE/`.
2. **One branch per issue**, named `<issue#>-<slug>`, for example `12-save-migration`. Never commit to `main`: the pre-push hook refuses it.
3. **A PR into `main`** whose description says `Closes #<issue>`. Follow `.github/PULL_REQUEST_TEMPLATE.md`.
4. **Clean commits.** Commits usually land on `main` as they are, so each one says what it does. No "wip" or "fix typo" commits: fold those in before the PR.
5. **Merging: ask the owner every time.** With a yes, **rebase and merge**. If the rebase isn't clean, **squash**. Never merge without that yes, even when CI is green.
6. **Docs travel with code.** Every code change (C#, `Tools~/` scripts, CI and hook scripts) updates the `Documentation~/code/` page that covers it, in the same PR. A PR that changes no code needs no docs change. Check it with `python3 Tools~/Docs/docs.py check --base main`; CI runs it on every PR.
7. **Test the change.** The package's own EditMode tests are in `Tests/Editor/` (assembly `Mudit.Core.Tests`). New logic comes with tests there; a bug fix comes with a test that fails before the fix. There's no Unity CI here: run them through a game. In Unland Snow, point the manifest at a local clone (`"com.mudit.core": "file:../../Mudit-Template-Unity"`) and add `"testables": ["com.mudit.core"]`, without committing either. Then run the EditMode tests, which include the game's, and the game's PlayMode test. Say in the PR how you checked.
8. **No AI attribution** in commits, PR titles or PR descriptions: no `Co-Authored-By` lines, no "Generated with" lines, no mention of an assistant.

## Where things go

- `Runtime/`: assembly `Mudit.Core`, namespaces `Mudit.Core.<Folder>`.
  - Services are an interface in `Interfaces/Services/` plus an implementation in `Services/`.
  - Each is registered in `RootLifetimeScope` as its interface and as `IRootService`. Registration order is boot order.
- `Editor/`: assembly `Mudit.Core.Editor`, editor only.
- `Tests/Editor/`: assembly `Mudit.Core.Tests`, the package's EditMode tests. Tests must never touch real player data: see the Save page.
- `Samples~/Default Setup/`: the starter content games import. Once imported, it belongs to the game.
- `Documentation~/` and `Tools~/`: docs and Python tooling. Unity ignores folders ending in `~`.
- **Every file Unity imports needs its `.meta`**, committed. The package cache is read-only, so a missing `.meta` breaks games. This includes root files like this one.
- **Third-party SDKs are optional:** code using Firebase or LevelPlay sits behind `#if MUDIT_FIREBASE` or `#if MUDIT_LEVELPLAY`.

## Docs map

**Start at `Documentation~/INDEX.md`.** It lists every doc with a one-line summary.

| Folder | What's in it |
|---|---|
| `Documentation~/code/` | One page per system: what it does, how its files connect, a Files table listing **every** file, and the gotchas |
| `Documentation~/guides/` | How-tos: setting up the package in a project |
| `Documentation~/decisions/` | Why things are the way they are |

Every doc starts with a header containing `summary:`. `code/` pages also have `system:`, `paths:` and `related:`.
- Regenerate the index with `python3 Tools~/Docs/docs.py index`.
- Check everything with `python3 Tools~/Docs/docs.py check --base main`.
- Tooling tests: `python3 Tools~/Git/test_pre_push.py`, `python3 Tools~/Docs/test_docs.py` and `python3 Tools~/CI/test_pr_rules.py`.

## Don't

- Push to `main`, or merge without asking the owner.
- Add game-specific code, or a hard dependency on an optional SDK.
- Commit a file Unity imports without its `.meta`, or change an existing `.meta`'s GUID.
- Leave a code change without its doc update.

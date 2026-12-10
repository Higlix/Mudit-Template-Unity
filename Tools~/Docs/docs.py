#!/usr/bin/env python3
"""Keeps Documentation~/ honest. Standard library only. See Documentation~/code/Tooling.md.
Copied from UnlandSnow's Tools/Docs/docs.py; only the repo settings below differ (this is a Unity package:
folders ending in ~ are ignored by Unity, so docs and tools live in Documentation~/ and Tools~/).

    python3 Tools~/Docs/docs.py index              # rewrite Documentation~/INDEX.md from every doc's title and summary
    python3 Tools~/Docs/docs.py check              # every code file is covered by a code/ page and listed in its
                                                  # Files table, no stale rows, every doc has a summary, INDEX is current
    python3 Tools~/Docs/docs.py check --base main  # also: every code file this branch changed has its page changed too

Each doc starts with a header:
    ---
    summary: One line.
    system: UI                        # code/ pages only
    paths:                            # code/ pages only: folders (ending /) or files this page covers
      - Runtime/Services/UIService/
    related: [Boot, SceneLoading]     # optional
    ---
"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
# ---------- repo settings ----------
DOCS = "Documentation~"
INDEX = "Documentation~/INDEX.md"
SECTIONS = [("code", "Code: one page per system"), ("design", "Design"), ("guides", "Guides"), ("decisions", "Decisions")]

# What counts as code: it needs a code/ page.
CODE_ROOTS = ("Runtime/", "Editor/", "Tests/", "Samples~/", "Tools~/", ".github/workflows/")
CODE_EXT = (".cs", ".shader", ".hlsl", ".cginc", ".py", ".yml", ".yaml")
CODE_DIRS = ("Tools~/Git/hooks/",)  # scripts without an extension
# ---------- end of repo settings ----------


def is_code(path):
    if not path.startswith(CODE_ROOTS):
        return False
    return path.endswith(CODE_EXT) or path.startswith(CODE_DIRS)


def parse_header(text):
    """The --- block at the top as a dict: scalars, `[a, b]` lists, and `- item` lists. None if there is none."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end < 0:
        return None
    out, key = {}, None
    for line in text[4:end].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        item = re.match(r"\s+-\s+(.*)$", line)
        if item and key:
            out.setdefault(key, [])
            out[key].append(item.group(1).strip())
            continue
        kv = re.match(r"(\w+):\s*(.*)$", line)
        if kv:
            key, value = kv.group(1), re.sub(r"\s+#.*$", "", kv.group(2)).strip()
            if value.startswith("[") and value.endswith("]"):
                out[key] = [v.strip() for v in value[1:-1].split(",") if v.strip()]
            elif value:
                out[key] = value
    return out


def title_of(text, fallback):
    m = re.search(r"^# (.+)$", text, re.M)
    return m.group(1).strip() if m else fallback


def files_rows(text):
    """Backticked names in the first column of the table under '## Files'."""
    m = re.search(r"^## Files\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return []
    rows = []
    for line in m.group(1).splitlines():
        cell = re.match(r"\|\s*`([^`]+)`", line)
        if cell:
            rows.append(cell.group(1))
    return rows


def covers(page_path, file):
    return file.startswith(page_path) if page_path.endswith("/") else file == page_path


def listed(file, rows):
    return any(file == r or file.endswith("/" + r) for r in rows)


def check_pages(pages, code_files, existing):
    """pages: {doc path: (header, text)} for the code/ pages. Returns (problems, owner) where owner maps code file -> page."""
    problems, owner = [], {}
    for doc, (header, text) in sorted(pages.items()):
        paths = header.get("paths") or []
        if not paths:
            problems.append(f"{doc}: no paths in its header")
        for p in paths:
            if p.endswith("/") and not any(f.startswith(p) for f in existing) or not p.endswith("/") and p not in existing:
                problems.append(f"{doc}: path {p} does not exist")
        mine = [f for f in code_files if any(covers(p, f) for p in paths)]
        rows = files_rows(text)
        for f in mine:
            if f in owner:
                problems.append(f"{f} is covered by both {owner[f]} and {doc}: give it one page")
            owner.setdefault(f, doc)
            if not listed(f, rows):
                problems.append(f"{doc}: {f} is missing from its Files table")
        for r in rows:
            if not any(f == r or f.endswith("/" + r) for f in mine):
                problems.append(f"{doc}: Files table lists `{r}`, which is not a code file under its paths")
    for f in code_files:
        if f not in owner:
            problems.append(f"{f} is code but no code/ page covers it (add it to a page's paths and Files table)")
    return problems, owner


def check_changes(changed, owner_now, owner_before):
    """Every changed code file needs its page changed in the same branch. Deleted files use the page that covered them."""
    problems = []
    for f in sorted(changed):
        if not is_code(f):
            continue
        page = owner_now.get(f) or owner_before.get(f)
        if page and page not in changed:
            problems.append(f"{f} changed but its page {page} did not")
    return problems


def build_index(docs):
    """docs: {path: (header, text)} for every doc. Returns INDEX.md's text."""
    out = ["# Docs index", "", "Every doc with its one-line summary. Generated by `python3 Tools~/Docs/docs.py index`: don't edit by hand.", ""]
    for folder, heading in SECTIONS:
        entries = sorted((p, h, t) for p, (h, t) in docs.items() if p.startswith(f"{DOCS}/{folder}/"))
        if not entries:
            continue
        out += [f"## {heading}", ""]
        for p, h, t in entries:
            out.append(f"- [{title_of(t, pathlib.Path(p).stem)}]({p[len(DOCS) + 1:]}): {(h or {}).get('summary', '')}")
        out.append("")
    return "\n".join(out)


# ---------- the repo ----------

def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def load_docs():
    docs = {}
    for p in sorted((ROOT / DOCS).rglob("*.md")):
        rel = p.relative_to(ROOT).as_posix()
        if rel != INDEX:
            text = p.read_text(encoding="utf-8")
            docs[rel] = (parse_header(text), text)
    return docs


def code_pages(docs):
    return {p: (h, t) for p, (h, t) in docs.items() if p.startswith(f"{DOCS}/code/") and h is not None}


def owners_at(ref):
    """Which page covered each code file at an older commit, so deleted files can still be traced to a page."""
    try:
        files = git("ls-tree", "-r", "--name-only", ref).splitlines()
    except subprocess.CalledProcessError:
        return {}
    pages = {}
    for f in files:
        if f.startswith(f"{DOCS}/code/") and f.endswith(".md"):
            text = git("show", f"{ref}:{f}")
            header = parse_header(text)
            if header:
                pages[f] = (header, text)
    code = [f for f in files if is_code(f)]
    return check_pages(pages, code, set(files))[1]


def main(argv):
    if len(argv) < 2 or argv[1] not in ("index", "check"):
        print(__doc__)
        return 2
    docs = load_docs()
    index_text = build_index(docs)
    if argv[1] == "index":
        (ROOT / INDEX).write_text(index_text, encoding="utf-8")
        print(f"wrote {INDEX} ({len(docs)} docs)")
        return 0

    tracked = set(git("ls-files").splitlines())
    untracked = set(git("ls-files", "--others", "--exclude-standard").splitlines())
    existing = {f for f in tracked | untracked if (ROOT / f).exists()}
    code_files = sorted(f for f in existing if is_code(f))
    problems = [f"{p}: no header with a summary" for p, (h, _) in docs.items() if not h or not h.get("summary")]
    page_problems, owner = check_pages(code_pages(docs), code_files, existing)
    problems += page_problems
    current = (ROOT / INDEX).read_text(encoding="utf-8") if (ROOT / INDEX).exists() else ""
    if current != index_text:
        problems.append(f"{INDEX} is out of date: run python3 Tools~/Docs/docs.py index")
    if "--base" in argv:
        base = argv[argv.index("--base") + 1]
        merge_base = git("merge-base", base, "HEAD").strip()
        changed = set(git("diff", "--name-only", merge_base).splitlines()) | untracked
        problems += check_changes(changed, owner, owners_at(merge_base))
    for p in problems:
        print("docs: " + p, file=sys.stderr)
    print(f"docs check: {len(code_files)} code files, {len(code_pages(docs))} system pages, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

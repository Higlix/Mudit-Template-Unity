"""Tests for the docs check. python3 Tools~/Docs/test_docs.py"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import docs  # noqa: E402

PAGE = """---
summary: Walls and the hammer.
system: Building
paths:
  - Runtime/Building/
  - Editor/Building/DemoWorldBuilder.Building.cs
related: [Items, Enemies]
---

# Building

## Files

| File | What it does |
|---|---|
| `Hammer.cs` | Places pieces. |
| `DemoWorldBuilder.Building.cs` | Builds them. |

## Gotchas
| `NotAFile.cs` | outside the Files section, ignored |
"""
HAMMER = "Runtime/Building/Hammer.cs"
BUILDER = "Editor/Building/DemoWorldBuilder.Building.cs"
PIECE = "Runtime/Building/BuildPiece.cs"


def run(code, page=PAGE):
    pages = {"Documentation~/code/Building.md": (docs.parse_header(page), page)}
    return docs.check_pages(pages, code, set(code))


class Header(unittest.TestCase):
    def test_parses_scalars_and_both_list_forms(self):
        h = docs.parse_header(PAGE)
        self.assertEqual(h["summary"], "Walls and the hammer.")
        self.assertEqual(h["paths"], ["Runtime/Building/", BUILDER])
        self.assertEqual(h["related"], ["Items", "Enemies"])

    def test_no_header(self):
        self.assertIsNone(docs.parse_header("# Title\n"))


class Code(unittest.TestCase):
    def test_what_counts_as_code(self):
        for f in (HAMMER, "Editor/VContainerSettingsPreloader.cs", "Samples~/Default Setup/Scripts/TestWorker.cs",
                  "Tools~/Docs/docs.py", "Tools~/Git/hooks/pre-push", ".github/workflows/ci.yml"):
            self.assertTrue(docs.is_code(f), f)
        for f in ("Samples~/Default Setup/Scenes/Boot.unity", "Runtime/Mudit.Core.asmdef", "Runtime/Boot.meta",
                  "AGENTS.md", "Documentation~/INDEX.md"):
            self.assertFalse(docs.is_code(f), f)


class Pages(unittest.TestCase):
    def test_clean_page_passes(self):
        problems, owner = run([HAMMER, BUILDER])
        self.assertEqual(problems, [])
        self.assertEqual(owner[HAMMER], "Documentation~/code/Building.md")

    def test_file_missing_from_table(self):
        problems, _ = run([HAMMER, BUILDER, PIECE])
        self.assertTrue(any("BuildPiece.cs is missing" in p for p in problems), problems)

    def test_stale_row(self):
        problems, _ = run([BUILDER])
        self.assertTrue(any("`Hammer.cs`, which is not a code file" in p for p in problems), problems)

    def test_uncovered_code(self):
        problems, _ = run([HAMMER, BUILDER, "Runtime/Waves/Coin.cs"])
        self.assertTrue(any("Coin.cs is code but no code/ page covers it" in p for p in problems), problems)

    def test_covered_twice(self):
        text = PAGE
        pages = {"Documentation~/code/A.md": (docs.parse_header(text), text), "Documentation~/code/B.md": (docs.parse_header(text), text)}
        problems, _ = docs.check_pages(pages, [HAMMER, BUILDER], {HAMMER, BUILDER})
        self.assertTrue(any("covered by both" in p for p in problems), problems)


class Changes(unittest.TestCase):
    owner = {HAMMER: "Documentation~/code/Building.md"}

    def test_code_change_without_page_change(self):
        self.assertEqual(len(docs.check_changes({HAMMER}, self.owner, {})), 1)

    def test_code_change_with_page_change(self):
        self.assertEqual(docs.check_changes({HAMMER, "Documentation~/code/Building.md"}, self.owner, {}), [])

    def test_deleted_file_uses_the_old_page(self):
        self.assertEqual(len(docs.check_changes({PIECE}, {}, {PIECE: "Documentation~/code/Building.md"})), 1)

    def test_non_code_needs_nothing(self):
        self.assertEqual(docs.check_changes({"Samples~/Default Setup/Scenes/Boot.unity", "AGENTS.md"}, self.owner, {}), [])


class Index(unittest.TestCase):
    def test_lists_each_doc_under_its_section(self):
        text = docs.build_index({"Documentation~/code/Building.md": (docs.parse_header(PAGE), PAGE),
                                 "Documentation~/guides/x.md": ({"summary": "How."}, "# Do X\n")})
        self.assertIn("## Code: one page per system", text)
        self.assertIn("- [Building](code/Building.md): Walls and the hammer.", text)
        self.assertIn("- [Do X](guides/x.md): How.", text)
        self.assertLess(text.index("Building"), text.index("Do X"))


if __name__ == "__main__":
    unittest.main()

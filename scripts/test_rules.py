"""Tests of scripts/rules.py: the pages that concern a file are named, and a page that cites what no
longer exists is refused.

    python3 -I -m unittest discover -s scripts -p 'test_*.py'
"""

import contextlib
import importlib.util
import io
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "rules.py"
spec = importlib.util.spec_from_file_location("rules", SCRIPT)
rules = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rules)

PAGE = """# Songs

Concerns: `crates/songs`,
`crates/*/formats`

- **A song is kept whole**, by `keep_whole` in `crates/songs/src/lib.rs`.

## Not built yet

- **It is kept twice**, by `keep_twice` in `crates/twice`.
"""


class Rules(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="rules-test-")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        subprocess.run(["git", "init", "--quiet", folder.name], check=True)
        self.write("crates/songs/src/lib.rs", "fn keep_whole() {}\n")
        self.write("crates/lists/formats/list.v1.json", "{}\n")
        self.write("crates/other/src/lib.rs", "")
        self.write("AGENTS.md", "# AGENTS.md\n")
        self.write("docs/rules/README.md", "- [Songs](songs.md)\n")
        self.write("docs/rules/songs.md", PAGE)

    def write(self, path, text):
        (self.root / path).parent.mkdir(parents=True, exist_ok=True)
        (self.root / path).write_text(text, encoding="utf-8")

    def refused(self, page, why):
        """The page, so written, is refused for this reason alone."""
        self.write("docs/rules/songs.md", page)
        problems = rules.check(self.root)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn(why, problems[0])

    def test_a_page_that_cites_what_exists_passes_whatever_is_not_built_yet(self):
        self.assertEqual(rules.check(self.root), [])

    def test_a_page_is_named_for_a_file_its_folder_and_a_folder_above(self):
        for path in (
            "crates/songs/src/lib.rs",
            "crates/songs",
            "crates",
            "crates/lists/formats/list.v1.json",
        ):
            with self.subTest(path):
                self.assertEqual(rules.concerning(self.root, path), ["docs/rules/songs.md"])

    def test_a_page_is_not_named_for_another_file(self):
        for path in ("crates/other/src/lib.rs", "crates/songs-of-others", "crates/lists/src"):
            with self.subTest(path):
                self.assertEqual(rules.concerning(self.root, path), [])

    def test_what_is_gone_is_refused(self):
        self.refused(PAGE.replace("crates/songs`", "crates/gone`"), "`crates/gone`")
        self.refused(PAGE.replace("crates/songs/src/lib.rs", "crates/songs/src/gone.rs"), "gone.rs")
        self.refused(PAGE.replace("keep_whole", "keep_gone"), "`keep_gone`")
        for gone in ("Song::keptGone", "Gone::keep_whole", "Gone", "GONE", "gone.rs"):
            with self.subTest(gone):
                self.refused(PAGE.replace("keep_whole", gone), f"`{gone}`")

    def test_a_name_that_documents_alone_hold_is_gone(self):
        self.write("docs/other.md", "`keep_gone`\n")
        self.refused(PAGE.replace("keep_whole", "keep_gone"), "`keep_gone`")

    def test_a_page_without_its_form_is_refused(self):
        self.refused(PAGE.replace("# Songs", "Songs"), "title")
        self.refused(PAGE.replace("Concerns:", "About:"), "Concerns:")

    def test_a_page_too_long_is_refused_its_links_addresses_aside(self):
        link = "[a](b.md \"a title\") "
        words = rules.PAGE_WORDS - len(PAGE.split())
        self.write("docs/rules/songs.md", PAGE + link * words)
        self.assertEqual(rules.check(self.root), [])
        self.refused(PAGE + link * (words + 1), "cut it by question")

    def test_a_page_that_the_readme_does_not_list_is_refused(self):
        self.write("docs/rules/README.md", "# Rules\n")
        self.refused(PAGE, "does not list it")

    def test_agents_md_too_long_is_refused(self):
        self.write("AGENTS.md", "a line\n" * rules.AGENTS_LINES)
        self.assertEqual(rules.check(self.root), [])
        self.write("AGENTS.md", "a line\n" * (rules.AGENTS_LINES + 1))
        self.assertIn("AGENTS.md", "".join(rules.check(self.root)))


class Asked(unittest.TestCase):
    """The command, asked about this repository's own files."""

    def ask(self, *paths):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = rules.main([str(rules.ROOT / path) for path in paths])
        return code, out.getvalue(), err.getvalue()

    def test_the_adrs_are_named_beside_the_pages(self):
        code, out, _ = self.ask("crates/player")
        self.assertEqual(code, 0)
        self.assertIn("docs/rules/drm.md", out)
        self.assertIn("docs/adr/README.md", out)

    def test_a_file_deleted_has_its_pages_still(self):
        code, out, _ = self.ask("crates/downloads/src/deleted.rs")
        self.assertEqual(code, 0)
        self.assertIn("docs/rules/drm.md", out)

    def test_a_path_unknown_is_said_and_the_next_is_answered(self):
        code, out, err = self.ask("nowhere/at_all.rs", "crates/player")
        self.assertEqual(code, 2)
        self.assertIn("nowhere/at_all.rs: not a file", err)
        self.assertIn("docs/rules/drm.md", out)

    def test_the_whole_repository_has_every_page(self):
        _, out, _ = self.ask(".")
        for page in rules.pages(rules.ROOT):
            self.assertIn(page.name, out)


if __name__ == "__main__":
    unittest.main()

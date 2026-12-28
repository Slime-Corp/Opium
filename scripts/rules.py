#!/usr/bin/env python3
"""Names the pages of docs/rules/ that concern a file, or checks them all.

    scripts/rules.py <path>...   the pages that concern these files or folders
    scripts/rules.py             check every page, and the length of AGENTS.md

A page starts with its title, then a paragraph `Concerns:` that lists the files it is about, between
backticks. The check refuses a page that docs/rules/README.md does not list, one without a title,
without that paragraph or too long, and one that cites, before `## Not built yet`, a path or a name
of the code that no longer exists. It cannot tell whether a rule is true.
"""

import re
import subprocess
import sys
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Every session reads AGENTS.md whole; a page is read whole too.
AGENTS_LINES = 120
PAGE_WORDS = 1000

CITED = re.compile(r"`([^`]+)`")
# A path of this repository: words joined by `/`, `*` standing for one of them.
PATH = re.compile(r"[\w.@*-]+(/[\w.@*-]+)+")
# A name that only code has: `snake_case`, `a::b`, `Capital`, each perhaps called, `f()`; and a source file's own.
NAME = re.compile(r"(?=.*(?:_|::|[A-Z]))\w+(?:::\w+)*(?:\(\))?")
SOURCE = re.compile(r"[\w-]+\.(?:rs|kt|py|sh)")


def tracked(root):
    """The repository's files, those not yet added included, as paths from its root."""
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root, check=True, capture_output=True, text=True,
    ).stdout
    return [name for name in listed.split("\0") if name and (root / name).is_file()]


def pages(root):
    return sorted(path for path in (root / "docs/rules").glob("*.md") if path.name != "README.md")


def concerned(text):
    paragraph = re.search(r"^Concerns: .*?(?=\n\n|\Z)", text, re.MULTILINE | re.DOTALL)
    return CITED.findall(paragraph.group()) if paragraph else []


def within(path, folder):
    """Whether `path` is `folder` or stands below it; `*` in `folder` stands for one name."""
    names, wanted = path.split("/"), folder.split("/")
    return len(names) >= len(wanted) and all(map(fnmatch, names, wanted))


def concerning(root, asked):
    """The pages that concern `asked`, a file or a folder of the repository."""
    return [
        page.relative_to(root).as_posix()
        for page in pages(root)
        if asked == "." or any(within(asked, path) or within(path, asked) for path in concerned(page.read_text(encoding="utf-8")))
    ]


def problems_of(text, files, words):
    """What is wrong with a page, given the repository's files and every word that is not a document's."""
    found = []
    if not text.startswith("# "):
        found.append("its first line is not its title")
    paths = concerned(text)
    if not paths:
        found.append("it has no paragraph `Concerns:` that names files between backticks")
    in_force = text.split("\n## Not built yet\n")[0]
    for cited in sorted({*paths, *CITED.findall(in_force)}):
        if cited in paths or PATH.fullmatch(cited):
            if not any(within(file, cited) for file in files):
                found.append(f"it cites `{cited}`, which does not exist")
        elif SOURCE.fullmatch(cited):
            if not any(file.endswith(f"/{cited}") for file in files):
                found.append(f"it cites `{cited}`, which does not exist")
        elif NAME.fullmatch(cited) and not words.issuperset(re.findall(r"\w+", cited)):
            found.append(f"it cites `{cited}`, which no file names any more")
    count = len(re.sub(r"\]\([^)]*\)", "]", text).split())  # a link's address is not read
    if count > PAGE_WORDS:
        found.append(f"{count} words, more than {PAGE_WORDS}: cut it by question")
    return found


def check(root):
    files = tracked(root)
    words = set()
    for file in files:
        if not file.endswith(".md"):
            words.update(re.findall(r"\w+", (root / file).read_text(encoding="utf-8", errors="ignore")))
    problems = []
    index = (root / "docs/rules/README.md").read_text(encoding="utf-8")
    for page in pages(root):
        found = problems_of(page.read_text(encoding="utf-8"), files, words)
        if f"]({page.name})" not in index:
            found.append("docs/rules/README.md does not list it")
        problems += [f"docs/rules/{page.name}: {problem}" for problem in found]
    lines = len((root / "AGENTS.md").read_text(encoding="utf-8").splitlines())
    if lines > AGENTS_LINES:
        problems.append(f"AGENTS.md: {lines} lines, more than {AGENTS_LINES}: every session reads them")
    return problems


def main(arguments):
    if not arguments:
        problems = check(ROOT)
        print("\n".join(problems) or "the pages of rules cite what exists", file=sys.stderr if problems else sys.stdout)
        return 1 if problems else 0
    unknown = False
    for argument in arguments:
        path = Path(argument).resolve()
        # A file just deleted still has its pages: they are found by its path.
        found = concerning(ROOT, path.relative_to(ROOT).as_posix()) if path.is_relative_to(ROOT) else []
        if found or path.is_relative_to(ROOT) and path.exists():
            print(f"{argument}: {', '.join(found) or 'no page'}")
        else:
            print(f"{argument}: not a file of this repository", file=sys.stderr)
            unknown = True
    print("On a topic that these pages do not hold, the ADRs in force rule: docs/adr/README.md lists them.")
    return 2 if unknown else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Check that :source: references survive translation unchanged.

A translated ``:source:`Lib/asyncio/coroutines.py``` must keep the exact
path from the original string; translating the file name breaks the link
to the CPython source.  Compares every ``:source:`` target in ``msgid``
with the ones in ``msgstr`` for each translated entry in the given .po
files (or every .po under the given directories, default: current dir).

SPDX-License-Identifier: CC0-1.0
"""

import ast
import re
import sys
from pathlib import Path

SOURCE_RE = re.compile(r":source:`([^`]+)`")
STRING_RE = re.compile(r'^\s*"(.*)"\s*$')


def _unescape(text):
    try:
        return ast.literal_eval('"' + text.replace('"', '\\"') + '"')
    except (SyntaxError, ValueError):
        return text


def parse_entries(lines):
    """Yield (msgid, msgstr) pairs from .po lines, skipping obsolete ones."""
    msgid = msgstr = None
    current = None
    for raw in lines:
        line = raw.strip()
        if line.startswith("#~") or line.startswith("#, fuzzy"):
            current = None
            continue
        if line.startswith("msgid "):
            if msgid is not None:
                yield msgid, msgstr or ""
            msgid, msgstr, current = "", None, "msgid"
            line = line[len("msgid "):]
        elif line.startswith("msgstr "):
            msgstr, current = "", "msgstr"
            line = line[len("msgstr "):]
        elif line.startswith(("msgid_plural", "msgstr[")):
            current = None
            continue
        match = STRING_RE.match(line)
        if match and current == "msgid":
            msgid += _unescape(match.group(1))
        elif match and current == "msgstr":
            msgstr += _unescape(match.group(1))
    if msgid is not None:
        yield msgid, msgstr or ""


def check_file(path):
    problems = []
    text = path.read_text(encoding="utf-8", errors="replace")
    for msgid, msgstr in parse_entries(text.splitlines()):
        if not msgid or not msgstr:
            continue  # header or untranslated entry
        expected = SOURCE_RE.findall(msgid)
        if expected and SOURCE_RE.findall(msgstr) != expected:
            problems.append(
                f"{path}: :source: reference changed in translation: "
                f"expected {expected}, found {SOURCE_RE.findall(msgstr)}"
            )
    return problems


def main(argv):
    roots = [Path(arg) for arg in argv[1:]] or [Path(".")]
    files = []
    for root in roots:
        files.extend(sorted(root.rglob("*.po")) if root.is_dir() else [root])
    problems = [problem for path in files for problem in check_file(path)]
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

#!/usr/bin/env python3
"""CITATION.cff names the version in Cargo.toml and the day of its CHANGELOG section.

GitHub's "Cite this repository" reads the file, and the tagged tree is what
people cite. Run this while preparing a release, before the tag, once
Cargo.toml and the CHANGELOG section are written.

    python3 scripts/sync_citation.py              rewrite the two lines
    python3 scripts/sync_citation.py --check      fail if they differ
    python3 scripts/sync_citation.py --check TAG  fail also if TAG is another version
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def only(name, pattern):
    """What the one line of a file that matches says; none, or two, is an error."""
    found = re.findall(pattern, read(name), re.MULTILINE)
    if len(found) != 1:
        raise SystemExit(f"{name}: {len(found)} lines match {pattern}, expected 1")
    return found[0]


def release():
    """The version and its day, as the project states them."""
    version = only("Cargo.toml", r'^version = "(.*)"$')
    day = only("CHANGELOG.md", rf"^## \[{re.escape(version)}\] - (\d{{4}}-\d{{2}}-\d{{2}})$")
    return version, day


def main(arguments):
    if arguments and (arguments[0] != "--check" or len(arguments) > 2):
        raise SystemExit("usage: sync_citation.py [--check [TAG]]")
    version, day = release()
    text = read("CITATION.cff")
    problems = []
    for field, value in (("version", version), ("date-released", day)):
        cited = only("CITATION.cff", rf'^{field}: "(.*)"$')
        if cited != value:
            problems.append(f"{field} is {cited}, expected {value}")
        text = re.sub(rf'(?m)^{field}: ".*"$', f'{field}: "{value}"', text)
    if arguments[1:] and arguments[1] != f"v{version}":
        problems.append(f"the tag is {arguments[1]}, the release is v{version}")
    if not arguments:
        (ROOT / "CITATION.cff").write_text(text, encoding="utf-8")
    elif problems:
        raise SystemExit("\n".join(f"CITATION.cff: {p}" for p in problems) + "\nRun: python3 scripts/sync_citation.py")
    print(f"CITATION.cff names {version}, released {day}")


if __name__ == "__main__":
    main(sys.argv[1:])

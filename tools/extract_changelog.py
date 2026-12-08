#!/usr/bin/env python3
"""Extract one CHANGELOG section for the GitHub Release notes.

Usage:
    python tools/extract_changelog.py --version 0.8.0 --out release-notes.md

Reads CHANGELOG.md, finds the ``## [<version>]`` heading (SemVer, optional
trailing title such as ``## [0.7.0] — critical audit fixes``) and writes the
section body (up to the next ``## `` heading) to --out.

Exit codes: 0 success, 2 version section not found.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SECTION_RE = re.compile(r"^##\s+\[(?P<version>[^\]]+)\]\s*(?P<rest>.*)$")


def extract(changelog_text: str, version: str) -> str:
    """Return the body of the ``## [version]`` section, without its heading."""
    lines = changelog_text.splitlines()
    start = None
    heading_suffix = ""
    for i, line in enumerate(lines):
        m = SECTION_RE.match(line)
        if m and m.group("version").strip() == version:
            start = i
            heading_suffix = m.group("rest").strip()
            break
    if start is None:
        raise KeyError(version)
    body: list[str] = []
    for line in lines[start + 1 :]:
        if line.startswith("## "):
            break
        body.append(line)
    text = "\n".join(body).strip("\n")
    if heading_suffix:
        return f"## [{version}] {heading_suffix}\n\n{text}\n"
    return f"## [{version}]\n\n{text}\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True, help="version without the leading v")
    parser.add_argument("--changelog", type=Path, default=Path("CHANGELOG.md"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        notes = extract(args.changelog.read_text(encoding="utf-8"), args.version)
    except KeyError:
        print(
            f"ERROR: no '## [{args.version}]' section in {args.changelog} — "
            "update the CHANGELOG before tagging.",
            file=sys.stderr,
        )
        return 2
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(notes, encoding="utf-8", newline="\n")
    print(f"Wrote {args.out} ({len(notes)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
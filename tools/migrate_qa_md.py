#!/usr/bin/env python3
"""One-off migration (ROADMAP P5): hand-maintained grammar-anki.tsv decks
become Markdown sources (grammar-qa.md); the TSVs are then regenerated.

Reads <level>/flashcards/grammar-anki.tsv (with or without a Question/Answer
header row) and writes <level>/flashcards/grammar-qa.md in the format
expected by tools/export_tsv.parse_grammar_qa:

    ### <question>
    <answer paragraph>

Run once; the regenerated TSVs and check_tsv_drift keep everything in sync
afterwards. Idempotent: refuses to overwrite an existing grammar-qa.md
unless --force.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

LEVELS = ("A1", "A2", "B1", "B2")

HEADER = """# Grammar Q/A — source for `grammar-anki.tsv`

<!-- Generated TSV: run `python tools/export_tsv.py --root .`. -->
<!-- Edit THIS file, never grammar-anki.tsv (gate: tools/check_tsv_drift.py). -->
<!-- Format: each `### heading` is one card question; the paragraph below is its answer. -->

## Cards
"""


def read_tsv_rows(path: Path) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        q = parts[0].strip()
        a = "\t".join(parts[1:]).strip()
        if q.lower() == "question":  # header row
            continue
        if not q:
            continue
        rows.append((q, a))
    return rows


def render_md(rows: list[tuple[str, str]]) -> str:
    out = [HEADER]
    for q, a in rows:
        out.append(f"### {q}")
        out.append("")
        out.append(a.replace("\t", " "))
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    for level in LEVELS:
        tsv = root / level / "flashcards" / "grammar-anki.tsv"
        md = root / level / "flashcards" / "grammar-qa.md"
        if not tsv.exists():
            print(f"SKIP  {tsv} (missing)")
            continue
        if md.exists() and not args.force:
            print(f"SKIP  {md} exists (use --force to overwrite)")
            continue
        rows = read_tsv_rows(tsv)
        md.parent.mkdir(parents=True, exist_ok=True)
        md.write_text(render_md(rows), encoding="utf-8", newline="\n")
        print(f"Wrote {md} cards={len(rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
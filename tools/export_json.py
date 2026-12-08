#!/usr/bin/env python3
"""Export practice-platform JSON decks from the Markdown corpus.

Markdown tables remain the source of truth (POLICY.md §3). This tool reuses
the parsers from ``export_tsv.py`` and writes one JSON file per level for the
static practice platform under ``app/data/``.

Output schema (per level file)
------------------------------
words: de, en, fa, gender, article, plural, cases
verbs: de, en, fa, praeteritum, perfekt, aux, class, frame, example

Usage
-----
    python tools/export_json.py [--root PATH] [--out PATH]

Exit codes: 0 success, 1 parse/export failure.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from export_tsv import LEVELS, parse_verbs, parse_words

WORD_KEYS = {
    "de": "German",
    "en": "English",
    "fa": "Persian",
    "gender": "Gender",
    "article": "Article",
    "plural": "Plural",
    "cases": "Cases",
}

VERB_KEYS = {
    "de": "German",
    "en": "English",
    "fa": "Persian",
    "praeteritum": "Präteritum",
    "perfekt": "Perfekt",
    "aux": "Auxiliary",
    "class": "Class",
    "frame": "Frame",
    "example": "Example",
}


def clean(value: str) -> str:
    """Single-line, tab-free cell text (safe for later TSV export)."""
    return " ".join((value or "").split())


def project(row: dict[str, str], keys: dict[str, str]) -> dict[str, str]:
    return {out: clean(row.get(src, "")) for out, src in keys.items()}


def export_level(root: Path, level: str, out_dir: Path) -> int:
    words = [project(r, WORD_KEYS) for r in parse_words(root / level / "vocabulary" / "words.md")]
    verbs = [project(r, VERB_KEYS) for r in parse_verbs(root / level / "vocabulary" / "verbs.md")]
    if not words and not verbs:
        print(f"ERROR: no rows parsed for {level}", file=sys.stderr)
        return 1
    payload = {"level": level, "words": words, "verbs": verbs}
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{level}.json"
    target.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
        newline="\n",
    )
    print(f"Wrote {target} words={len(words)} verbs={len(verbs)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path, default=None, help="output directory (default: <root>/app/data)")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    out_dir = (args.out or root / "app" / "data").resolve()
    rc = 0
    for level in LEVELS:
        rc |= export_level(root, level, out_dir)
    return rc


if __name__ == "__main__":
    sys.exit(main())
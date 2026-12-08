#!/usr/bin/env python3
"""Export Anki TSV decks from Markdown vocabulary/verb tables.

Markdown tables are the source of truth. This tool normalizes known header
families into one output schema and writes tab-separated files under
``<level>/flashcards/``.

Output schemas
--------------
vocabulary-anki.tsv
    German, English, Persian, Gender, Article, Plural, Cases, Example

verbs-anki.tsv
    German, English, Persian, Präteritum, Perfekt, Auxiliary, Class, Frame, Example

grammar-anki.tsv (ROADMAP P5 — generated, not hand-maintained)
    Question, Answer — from ``<level>/flashcards/grammar-qa.md``
    (each ``### heading`` is one card question; the paragraph below is the answer)

phrases-anki.tsv (ROADMAP P5 — generated, not hand-maintained)
    Question, Answer — from the German/English/Persian tables in
    ``<level>/phrases/*.md`` (Persian-script-only tables are skipped)

Usage
-----
    python tools/export_tsv.py [--root PATH] [--level A1] [--dry-run]

Exit codes: 0 success, 1 parse/export failure.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

LEVELS = ("A1", "A2", "B1", "B2")

GENDER_MAP = {
    "maskulin": "Maskulin",
    "m": "Maskulin",
    "m.": "Maskulin",
    "feminin": "Feminin",
    "f": "Feminin",
    "f.": "Feminin",
    "neutral": "Neutral",
    "neutrum": "Neutral",
    "n": "Neutral",
    "n.": "Neutral",
    "plural": "Plural",
}

CLASS_MAP = {
    "regular": "reg.",
    "reg": "reg.",
    "reg.": "reg.",
    "ja": "reg.",
    "yes": "reg.",
    "irregular": "irr.",
    "irr": "irr.",
    "irr.": "irr.",
    "nein": "irr.",
    "no": "irr.",
}


def split_row(line: str) -> list[str] | None:
    s = line.strip()
    if not (s.startswith("|") and s.endswith("|") and s.count("|") >= 3):
        return None
    if re.match(r"^\|[\s|:-]+\|$", s):
        return None
    cells = [c.strip() for c in s.strip("|").split("|")]
    if not cells:
        return None
    # drop pure separator
    if all(set(c) <= set("-: ") and c for c in cells):
        return None
    return cells


def is_header(cells: list[str]) -> bool:
    joined = " ".join(cells).lower()
    return any(
        key in joined
        for key in (
            "german",
            "english",
            "persian",
            "präteritum",
            "prateritum",
            "gender",
            "article",
        )
    )


def strip_emoji(text: str) -> str:
    # remove status emoji but keep the lemma
    out = re.sub(r"[🔵🔴🟢🟡⭐💡]\s*", "", text)
    return out.strip()


def article_from_lemma(lemma: str) -> tuple[str, str]:
    m = re.match(r"^(der|die|das)\s+(.+)$", lemma, re.I)
    if not m:
        return lemma.strip(), ""
    art = m.group(1).lower()
    rest = m.group(2).strip()
    return rest, art


def gender_from_article(article: str) -> str:
    return {"der": "Maskulin", "die": "Feminin", "das": "Neutral"}.get(article, "")


def normalize_class(value: str, prateritum: str) -> str:
    v = (value or "").strip().lower()
    base = CLASS_MAP.get(v, "")
    sep = " (sep)" if "sep" in v or value.lower().endswith("sep") else ""
    # B2: "reg." / "irr." already; A1: "Irregular (sep)" etc.
    if not base:
        if "irr" in v:
            base = "irr."
        elif "reg" in v:
            base = "reg."
        elif v in {"yes", "ja"}:
            # B1 Separable Yes with irregular stem?
            base = "irr." if re.search(r"\b(kam|fuhr|ging|stieg|lud|gab|nahm|stand|zog|riet|bat)\b", prateritum, re.I) else "reg."
            sep = " (sep)"
        elif v in {"no", "nein"}:
            base = "irr." if re.search(r"\b(kam|fuhr|ging|stieg|lud|gab|nahm|stand|zog|riet|bat|sprach)\b", prateritum, re.I) else "reg."
        else:
            base = value.strip() or "—"
    if "sep" in value.lower() and not sep:
        sep = " (sep)"
    # derive from form if Regular/empty but irregular stem present
    if base == "reg." and re.search(
        r"\b(kam|fuhr|ging|stieg|lud|gab|nahm|stand|zog|riet|bat|sprach|schrieb)\b",
        prateritum,
        re.I,
    ):
        base = "irr."
    return f"{base}{sep}"


def parse_verbs(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    if not path.exists():
        return rows
    header: list[str] | None = None
    idx: dict[str, int] = {}
    in_verb_table = False
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        cells = split_row(line)
        if not cells:
            continue
        if is_header(cells):
            low = " ".join(c.lower() for c in cells)
            verb_header = any(k in low for k in ("präteritum", "perfekt", "class", "auxiliary"))
            if header is None or verb_header:
                header = [c.lower() for c in cells]
                idx = {}
                for i, h in enumerate(header):
                    idx[h] = i
            in_verb_table = verb_header
            continue
        if header is None or not in_verb_table:
            continue
        if len(cells) < 3:
            continue

        def get(*names: str) -> str:
            for n in names:
                for key, i in idx.items():
                    if n in key and i < len(cells):
                        return cells[i]
            return ""

        german = strip_emoji(get("german", "verb"))
        if not german or german.lower() in {"german", "#"}:
            continue
        # skip section-like rows
        if re.match(r"^#+\s", line.strip()):
            continue

        english = get("english")
        persian = get("persian")
        prateritum = get("präteritum", "prateritum", "past")
        perfect = get("perfekt", "perfect")
        # B2 "Perfekt (haben)" may only have haben form; Auxiliary separate or implied
        auxiliary = get("auxiliary", "aux")
        if not auxiliary:
            low = perfect.lower()
            if low.startswith("ist ") or " ist " in f" {perfect}":
                auxiliary = "sein"
            elif perfect:
                auxiliary = "haben"
        klass_src = get("class", "type", "regular", "separable")
        frame = get("frame", "case", "cases")
        example = get("example")

        # B1 Present (ich) is not needed for TSV export of forms
        # If Präteritum empty but Past (ich) present, already mapped via "past"
        if not prateritum:
            prateritum = get("past")
        if not perfect:
            perfect = get("perfect")

        rows.append(
            {
                "German": german,
                "English": english,
                "Persian": persian,
                "Präteritum": prateritum,
                "Perfekt": perfect,
                "Auxiliary": auxiliary,
                "Class": normalize_class(klass_src, prateritum),
                "Frame": frame.replace("Cases", "").strip() or "—",
                "Example": example,
            }
        )
    return rows


def parse_words(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    if not path.exists():
        return rows
    header: list[str] | None = None
    idx: dict[str, int] = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        cells = split_row(line)
        if not cells:
            continue
        if is_header(cells) and "german" in " ".join(cells).lower() and header is None:
            header = [c.lower() for c in cells]
            for i, h in enumerate(header):
                idx[h] = i
            continue
        if header is None:
            continue
        if len(cells) < 4:
            continue

        def get(*names: str) -> str:
            for n in names:
                for key, i in idx.items():
                    if n in key and i < len(cells):
                        return cells[i]
            return ""

        raw = strip_emoji(cells[idx.get("german", 0)] if "german" in idx else cells[0])
        # skip adjective/verb filler rows
        if not raw:
            continue
        lemma, article_from_lemma_field = article_from_lemma(raw)
        gender = get("gender")
        gender_norm = GENDER_MAP.get(gender.strip().lower().rstrip("."), gender)
        article = get("article")
        if not article and article_from_lemma_field:
            article = article_from_lemma_field
            if not gender_norm:
                gender_norm = gender_from_article(article)
        # B2 style: lemma already "die Hypothese", Gender "f."
        if not gender_norm and article_from_lemma_field:
            gender_norm = gender_from_article(article_from_lemma_field)
        plural = get("plural")
        cases = get("case")
        example = get("example")
        if not lemma or lemma.lower() == "german":
            continue
        rows.append(
            {
                "German": lemma,
                "English": get("english"),
                "Persian": get("persian"),
                "Gender": gender_norm or "—",
                "Article": article or "—",
                "Plural": plural or "—",
                "Cases": cases or "—",
                "Example": example or "—",
            }
        )
    return rows


def write_tsv(path: Path, rows: list[dict[str, str]], fields: list[str], dry: bool) -> None:
    lines = ["\t".join(fields)]
    for row in rows:
        lines.append("\t".join(row.get(f, "").replace("\t", " ").strip() for f in fields))
    text = "\n".join(lines) + "\n"
    if dry:
        print(f"DRY {path} rows={len(rows)}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote {path} rows={len(rows)}")


VERB_FIELDS = ["German", "English", "Persian", "Präteritum", "Perfekt", "Auxiliary", "Class", "Frame", "Example"]
WORD_FIELDS = ["German", "English", "Persian", "Gender", "Article", "Plural", "Cases", "Example"]
QA_FIELDS = ["Question", "Answer"]

QA_HEADING = re.compile(r"^###\s+(.+?)\s*$")
SECTION_HEADING = re.compile(r"^##\s+")


def clean_cell(value: str) -> str:
    """Single-line cell text: strip bold markers and collapse whitespace."""
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", value or "")
    return re.sub(r"\s+", " ", text).strip()


def parse_grammar_qa(path: Path) -> list[dict[str, str]]:
    """Parse ``grammar-qa.md``: ``### question`` headings with an answer body.

    ``##`` headings are group labels (card boundary, not a card). Answers are
    the non-empty lines between headings, collapsed to one line.
    """
    rows: list[dict[str, str]] = []
    if not path.exists():
        return rows
    question: str | None = None
    body: list[str] = []

    def flush() -> None:
        nonlocal question, body
        if question is not None:
            answer = re.sub(r"\s+", " ", " ".join(body)).strip()
            rows.append({"Question": question, "Answer": answer or "—"})
        question = None
        body = []

    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if s.startswith("###"):
            flush()
            m = QA_HEADING.match(s)
            if m:
                question = clean_cell(m.group(1))
            continue
        if SECTION_HEADING.match(s):
            flush()  # group label ends the previous card, starts no card
            continue
        if s.startswith("<!--") or s.startswith("# "):
            continue  # comments and the file title are not cards
        if question is not None and s and s != "---":
            body.append(s)
    flush()
    return rows


def _raw_table_cells(line: str) -> list[str] | None:
    s = line.strip()
    if not (s.startswith("|") and s.endswith("|")):
        return None
    return [c.strip() for c in s.strip("|").split("|")]


def parse_phrases(path: Path) -> list[dict[str, str]]:
    """Parse a phrases Markdown file into Q/A cards.

    Accepts tables whose header contains German, English and Persian columns in
    any order, with an optional leading ``#`` column and an optional trailing
    note column (e.g. A1 "When to Use"). Persian-script-only tables (the
    فارسی section of A1) are skipped because their headers do not match.
    Duplicates (by German phrase, case-insensitive) keep the first occurrence.
    """
    rows: list[dict[str, str]] = []
    if not path.exists():
        return rows
    seen: set[str] = set()
    cols: dict[str, int] | None = None
    extra_idx: int | None = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        cells = _raw_table_cells(line)
        if cells is None:
            cols = None  # any non-table line closes the current table
            extra_idx = None
            continue
        if cells and all(set(c) <= set("-: ") for c in cells):
            continue  # separator row keeps the active column mapping
        low = [c.lower() for c in cells]
        if "german" in low and "english" in low and "persian" in low:
            cols = {"german": low.index("german"), "english": low.index("english"), "persian": low.index("persian")}
            others = [i for i, c in enumerate(low) if c and c not in ("german", "english", "persian", "#")]
            extra_idx = others[0] if len(others) == 1 else None
            continue
        if cols is None:
            continue

        def at(name: str) -> str:
            i = cols[name]
            return clean_cell(cells[i]) if i < len(cells) else ""

        german = at("german")
        if not german or german == "#":
            continue
        key = german.lower()
        if key in seen:
            continue
        seen.add(key)
        english = at("english")
        persian = at("persian")
        note = ""
        if extra_idx is not None and extra_idx < len(cells):
            note = clean_cell(cells[extra_idx])
        answer_parts = [p for p in (persian, f"({english})" if english else "") if p]
        answer = " ".join(answer_parts)
        if note:
            answer = f"{answer} - {note}" if answer else note
        rows.append({"Question": german, "Answer": answer or "—"})
    return rows


def parse_phrases_dir(root: Path, level: str) -> list[dict[str, str]]:
    """Aggregate Q/A cards from every Markdown file in ``<root>/<level>/phrases/``."""
    rows: list[dict[str, str]] = []
    folder = root / level / "phrases"
    if folder.is_dir():
        for md in sorted(folder.glob("*.md")):
            rows.extend(parse_phrases(md))
    return rows


def parse_words_all(root: Path, level: str) -> list[dict[str, str]]:
    """Core vocabulary list plus the optional stretch file (ROADMAP C3).

    B2 keeps its C1-leaning abstracts in ``vocabulary/stretch.md``; the core
    list in ``words.md`` stays B2-general. Exports read core first.
    """
    rows = parse_words(root / level / "vocabulary" / "words.md")
    stretch = root / level / "vocabulary" / "stretch.md"
    if stretch.exists():
        rows = rows + parse_words(stretch)
    return rows


def export_level(root: Path, level: str, dry: bool) -> int:
    verbs = parse_verbs(root / level / "vocabulary" / "verbs.md")
    words = parse_words_all(root, level)
    if not verbs and not words:
        print(f"ERROR: no rows parsed for {level}", file=sys.stderr)
        return 1
    write_tsv(root / level / "flashcards" / "verbs-anki.tsv", verbs, VERB_FIELDS, dry)
    write_tsv(root / level / "flashcards" / "vocabulary-anki.tsv", words, WORD_FIELDS, dry)
    grammar = parse_grammar_qa(root / level / "flashcards" / "grammar-qa.md")
    write_tsv(root / level / "flashcards" / "grammar-anki.tsv", grammar, QA_FIELDS, dry)
    phrases = parse_phrases_dir(root, level)
    write_tsv(root / level / "flashcards" / "phrases-anki.tsv", phrases, QA_FIELDS, dry)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--level", choices=LEVELS, help="export one level only")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    levels = (args.level,) if args.level else LEVELS
    rc = 0
    for level in levels:
        rc |= export_level(root, level, args.dry_run)
    return rc


if __name__ == "__main__":
    sys.exit(main())

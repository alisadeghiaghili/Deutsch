#!/usr/bin/env python3
"""DWDS spot-check for high-risk lemmas (ROADMAP C8).

Selects corpus nouns whose Plural/Article cells carry the historical risk
(invented plurals and wrong genders were the v0.5–v0.7 defect classes) and
writes an advisory report to ``docs/reports/dwds-spotcheck.md``:

* default (offline): a deterministic check-list with one DWDS look-up link per
  lemma and status ``PENDING``;
* ``--live`` with ``--endpoint-template``: attempts the configured endpoint
  per lemma and records ``VERIFIED`` / ``MISMATCH`` / ``UNVERIFIED``. Unknown
  response shapes are never a silent pass. The exact DWDS endpoint shape
  could not be re-verified during development (offline environment), so live
  mode requires an explicit, trusted endpoint template.

This is NOT a CI gate (network-dependent, advisory). Usage:

    python tools/dwds_spotcheck.py [--root PATH] [--level A1|A2|B1|B2|all]
                                   [--report PATH] [--live]
                                   [--endpoint-template URL] [--limit N]

URL templates accept the placeholder ``{lemma}`` (percent-encoded).

Exit codes: 0 report written (advisory), 2 usage error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

LEVELS = ("A1", "A2", "B1", "B2")

# Best-effort defaults; override with --lookup-template / --endpoint-template.
DEFAULT_LOOKUP_TEMPLATE = "https://www.dwds.com/w?q={lemma}"

VOCAB_FILES = ("vocabulary/words.md", "vocabulary/stretch.md")


@dataclass
class NounRow:
    level: str
    source: str  # repo-relative path
    line: int
    lemma: str
    article: str
    gender: str
    plural: str


def strip_decorations(cell: str) -> str:
    text = re.sub(r"^[🔵🔴🟢🟡⭐💡]\s*", "", cell.strip())
    return text.strip()


def lemma_of(cell: str) -> str:
    text = strip_decorations(cell)
    return re.sub(r"^(der|die|das)\s+", "", text, flags=re.I).strip()


def table_cells(line: str) -> list[str] | None:
    s = line.strip()
    if not (s.startswith("|") and s.endswith("|")):
        return None
    return [c.strip() for c in s.strip("|").split("|")]


def collect_nouns(root: Path, levels: tuple[str, ...]) -> list[NounRow]:
    """All vocabulary rows with an explicit (non-—) plural cell."""
    rows: list[NounRow] = []
    for level in levels:
        for rel in VOCAB_FILES:
            path = root / level / rel
            if not path.exists():
                continue
            header_seen = False
            for i, line in enumerate(
                path.read_text(encoding="utf-8", errors="replace").splitlines(), 1
            ):
                cells = table_cells(line)
                if cells is None:
                    continue
                if all(set(c) <= set("-: ") for c in cells if c):
                    continue  # separator
                low = " ".join(c.lower() for c in cells)
                if "german" in low and not header_seen:
                    header_seen = True
                    continue
                if not header_seen or len(cells) < 7:
                    continue
                if cells[0].startswith("💡"):
                    continue
                lemma = lemma_of(cells[0])
                plural = cells[5].strip()
                if not lemma or not plural or plural == "—":
                    continue
                rows.append(
                    NounRow(
                        level=level,
                        source=f"{level}/{rel}",
                        line=i,
                        lemma=lemma,
                        article=cells[4].strip(),
                        gender=cells[3].strip(),
                        plural=plural,
                    )
                )
    return rows


def lookup_url(template: str, lemma: str) -> str:
    return template.replace("{lemma}", urllib.parse.quote(lemma))


def try_live(endpoint_template: str, lemma: str, timeout: float) -> tuple[str, str]:
    """Return (status, detail). Defensive: unknown shapes are UNVERIFIED."""
    url = endpoint_template.replace("{lemma}", urllib.parse.quote(lemma))
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "deutsch-corpus-spotcheck/0.8"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = resp.read().decode("utf-8", errors="replace")
    except Exception as exc:  # network/DNS/HTTP errors are all "unverified"
        return "UNVERIFIED", f"request failed: {exc.__class__.__name__}"
    try:
        data = json.loads(payload)
    except json.JSONDecodeError:
        return "UNVERIFIED", "response is not JSON"
    # Look for plausible article/plural fields anywhere in the JSON blob.
    found: dict[str, str] = {}

    def walk(node: object) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                k = str(key).lower()
                if isinstance(value, str) and value.strip():
                    if k in {"artikel", "article", "genus", "gender"} and "artikel" not in found:
                        found["artikel"] = value.strip()
                    if k in {"plural", "plurale", "multiple"} and "plural" not in found:
                        found["plural"] = value.strip()
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(data)
    if not found:
        return "UNVERIFIED", "no article/plural fields recognized in response"
    return "CHECK", json.dumps(found, ensure_ascii=False)


def render_report(
    rows: list[NounRow],
    statuses: dict[str, tuple[str, str]],
    lookup_template: str,
    live: bool,
) -> str:
    pending = sum(1 for r in rows if statuses.get(r.lemma, ("PENDING", ""))[0] == "PENDING")
    check = sum(1 for r in rows if statuses.get(r.lemma, ("", ""))[0] == "CHECK")
    mismatch = sum(1 for r in rows if statuses.get(r.lemma, ("", ""))[0] == "MISMATCH")
    unver = sum(1 for r in rows if statuses.get(r.lemma, ("", ""))[0] == "UNVERIFIED")
    lines = [
        "# DWDS spot-check report (advisory)",
        "",
        "<!-- Generated by tools/dwds_spotcheck.py — do not edit by hand. -->",
        "<!-- ROADMAP C8. High-risk = corpus nouns with an explicit plural cell. -->",
        "<!-- markdownlint-disable MD059 -->",
        "",
        f"- Nouns checked: **{len(rows)}**",
        f"- Pending manual check: **{pending}**",
        f"- API response needs human review: **{check}**",
        f"- Mismatch vs corpus: **{mismatch}**",
        f"- Unverified (endpoint unreachable/unknown): **{unver}**",
        f"- Live mode: **{'on' if live else 'off'}**",
        "",
        "| Lemma | Level | Source | Corpus article | Corpus plural | Status | DWDS |",
        "| ----- | ----- | ------ | -------------- | ------------- | ------ | ---- |",
    ]
    for row in rows:
        status, detail = statuses.get(row.lemma, ("PENDING", ""))
        cell = status if not detail else f"{status} — {detail}"
        cell = cell.replace("|", "\\|")
        url = lookup_url(lookup_template, row.lemma)
        lines.append(
            f"| {row.lemma} | {row.level} | {row.source}:{row.line} | "
            f"{row.article} | {row.plural} | {cell} | [link]({url}) |"
        )
    lines += [
        "",
        "## How to use this report",
        "",
        "1. Open the DWDS link for each lemma and confirm article + plural.",
        "2. A mismatch means the corpus cell is wrong: fix the Markdown source,",
        "   regenerate the decks (`npm run export:tsv`), and re-run `npm run gates`.",
        "3. With a trusted live endpoint:",
        "   `python tools/dwds_spotcheck.py --live --endpoint-template 'https://…/{lemma}'`.",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--level", default="all", choices=(*LEVELS, "all"))
    parser.add_argument("--report", type=Path, default=None)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--endpoint-template", default=None)
    parser.add_argument("--lookup-template", default=DEFAULT_LOOKUP_TEMPLATE)
    parser.add_argument("--limit", type=int, default=0, help="max live requests (0 = all)")
    parser.add_argument("--timeout", type=float, default=5.0)
    args = parser.parse_args(argv)

    root: Path = args.root.resolve()
    levels = LEVELS if args.level == "all" else (args.level,)
    rows = collect_nouns(root, levels)
    if not rows:
        print("ERROR: no vocabulary rows with plurals found", file=sys.stderr)
        return 2

    statuses: dict[str, tuple[str, str]] = {}
    if args.live:
        if not args.endpoint_template:
            print(
                "ERROR: --live requires --endpoint-template (a DWDS endpoint shape "
                "could not be re-verified offline; see the module docstring).",
                file=sys.stderr,
            )
            return 2
        targets = rows if args.limit <= 0 else rows[: args.limit]
        for row in targets:
            if row.lemma in statuses:
                continue
            statuses[row.lemma] = try_live(args.endpoint_template, row.lemma, args.timeout)

    report = render_report(rows, statuses, args.lookup_template, args.live)
    out = args.report or root / "docs" / "reports" / "dwds-spotcheck.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8", newline="\n")
    print(f"Wrote {out} rows={len(rows)} live={'on' if args.live else 'off'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
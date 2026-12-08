# Deutsch Lernen — Personal German Study Notes

Bilingual (Persian/English) German reference organized by CEFR level (A1–B2).

Accuracy rules, schema, and release process: see [`POLICY.md`](POLICY.md).  
Planned work: [`docs/ROADMAP.md`](docs/ROADMAP.md).  
Change history: [`CHANGELOG.md`](CHANGELOG.md).  
Contributing, conduct, security, and support: see [`CONTRIBUTING.md`](CONTRIBUTING.md), [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md), [`SECURITY.md`](SECURITY.md), and [`SUPPORT.md`](SUPPORT.md).

## Structure

```
Deutsch/
├── A1/ … A2/ … B1/ … B2/
│   ├── vocabulary/     # words.md + verbs.md
│   ├── grammar/        # topic files (A1 also has vhs-a1-zielpunkte.md)
│   ├── flashcards/     # Markdown decks + Anki-importable TSV
│   ├── phrases/        # everyday expressions
│   ├── listening/      # comprehension / pronunciation
│   └── dw/             # Deutsche Welle course pointers
├── B2/B2.md            # B2 grammar index
├── tools/              # corpus validator and repair helpers
├── legacy/             # superseded root drafts (do not study from these)
├── POLICY.md
├── CHANGELOG.md
└── README.md
```

## Target audience

Persian speakers learning German from A1 through B2.

## Measured content size

Approximate table data rows (vocabulary/verbs) and grammar file counts:

| Level | Vocabulary rows | Verb rows | Grammar files |
| ------- | ----------------: | ----------: | --------------: |
| A1 | 692 | 105 | 22 |
| A2 | 748 | 149 | 11 |
| B1 | 1122 | 175 | 11 |
| B2 | 378 | 167 | 10 |

Counts are approximate (header/separator rows excluded). Prefer the files over README if they disagree after a large edit; re-run a row count before claiming new totals.

## How to study

1. Open the level **resources** file first — named books, DW units, YouTube series, podcasts, and URLs:
   - [`A1/resources.md`](A1/resources.md)
   - [`A2/resources.md`](A2/resources.md)
   - [`B1/resources.md`](B1/resources.md)
   - [`B2/resources.md`](B2/resources.md)
2. Start vocabulary/verbs for that level, then work the grammar folder in order.
3. Drill `flashcards/` (Anki TSV, tab-separated).
4. Use `listening/` and `phrases/` weekly; follow `dw/` for course maps.
5. Advance to the next level only when the weekly loop feels stable (`B2/B2.md` indexes advanced grammar).

## Vocabulary table format

| German | English | Persian | Gender | Article | Plural | Cases |
| -------- | --------- | --------- | -------- | --------- | -------- | ------- |

Color: 🔵 Maskulin · 🔴 Feminin · 🟢 Neutral · 🟡 Plural-only

## Verb table format

| German | English | Persian | Präteritum | Perfekt | Auxiliary | Class | Frame | Example |
| -------- | --------- | --------- | ------------ | --------- | ----------- | ------- | ------- | --------- |

`Class` is `reg.` / `irr.` / `reg. (sep)` / `irr. (sep)` / `refl.` and must match the forms shown.

## Anki

Each level’s `flashcards/` folder contains TSV files. Import in Anki with **Tab** as separator.

**Source of truth is Markdown.** Regenerate vocabulary/verb decks:

```bash
python tools/export_tsv.py --root .
# or: npm run export:tsv
```

Grammar/phrases TSV remain hand-maintained two-column Q/A decks.
Full column contracts: [`docs/SCHEMA.md`](docs/SCHEMA.md).

## Quality gate

```bash
python tools/validate_corpus.py --root .
```

This checks corruption characters, mixed-script Persian, article/gender coherence, obvious verb-form mistakes, TSV shape, listening filenames, and internal links. CI runs the same script on every push/PR.

## Sources

- Starten wir! A1–B2 (primary coursebook path)
- Hueber / official word lists
- Deutsche Welle: Nicos Weg, Deutsch warum nicht?
- Busuu, Duolingo, Memrise (supplementary)
- VHS A1 curriculum notes

## License / use

Personal study notes. Verify critical grammar against Duden or DWDS before exam use.

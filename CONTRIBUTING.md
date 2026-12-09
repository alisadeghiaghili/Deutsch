# Contributing

Thanks for helping improve this German study corpus!

## What this repo is

A bilingual (English/Persian) CEFR German reference for A1–B2: vocabulary, verbs, grammar, phrases, listening, and Anki-ready flashcards. The guiding principle is **accuracy over volume** — a wrong gender or verb form is worse than a missing entry.

## Authoritative content policy

**[POLICY.md](POLICY.md)** is the source of truth for linguistic accuracy, table schemas, CEFR level placement, resource rules, and the release process. **Read it before contributing content.** This file covers the mechanics only.

## Ground rules

1. German is the source of truth for forms. Verify infinitive, gender, plural, Präteritum, Partizip II, auxiliary, and case/preposition frames against Duden, DWDS, PONS, or Langenscheidt before merging.
2. No invented plurals, no fake verbs, no mixed-script Persian glosses (POLICY §2).
3. Markdown tables are the source of truth. The `*-anki.tsv` decks under `*/flashcards/` are **generated** — never hand-edit them; regenerate with `npm run export:tsv`.
4. One focused pull request ≈ one week of work (POLICY §8.3).

## Getting started

Requirements: **Python 3.12+**, **Node 20+**, git.

```bash
git clone https://github.com/alisadeghiaghili/learn-deutsch.git
cd learn-deutsch
npm ci                              # locked Node dependencies (package-lock.json is committed)
python -m pip install -e ".[dev]"   # pytest for the tool tests
python tools/validate_corpus.py --root .
```

## Quality gates (all must pass)

```bash
npm run gates   # validate_corpus + find_duplicates + check_tsv_drift + pytest
npm run lint    # markdownlint (locked via package-lock.json)
npm test        # just the pytest tool suite
```

CI runs the same gates (including the `tests/` pytest suite), markdownlint, and an offline internal-link check (lychee). A pull request with a failing gate will not be merged.

### Common gate failures

| Symptom | Fix |
| --- | --- |
| TSV drift | You edited a Markdown table without regenerating: run `npm run export:tsv`, commit Markdown **and** TSV together. |
| Duplicate lemmas | `npm run dedupe:check` lists them; merge or remove the duplicates. |
| Validator error | The message gives `file:line` and the rule; see POLICY §2 (accuracy) and §3 (schema). |
| markdownlint error | Run `npm run lint`; fix the reported rule (usually blank lines around headings/lists/tables). |
| Broken internal link | A relative link points at a missing file; fix the path or remove the link. |
| pytest failure | A corpus tool regressed: run `npm test` locally; the traceback names the tool and case. Fix the tool (or its test) before touching content. |

## Workflow

1. Branch from `main` using `<type>/<topic>`, e.g. `content/plurals-b2`, `fix/a1-verbs`, `docs/roadmap`, `ci/link-check`. The type matches the commit convention below.
2. Make focused changes. If you touched a vocabulary or verb table, regenerate the TSVs.
3. Run `npm run gates` and `npm run lint` locally — both must be green.
4. Open a pull request. Commits follow **Conventional Commits** (POLICY §8): `feat:`, `fix:`, `docs:`, `chore:`, `ci:`, `refactor:`, `content:`. Prefer `content:` for linguistic corrections; subject in English, imperative mood.
5. Pull requests are merged with a **merge commit** (no squash), keeping the history readable as a sequence of focused changes.
6. After merge to `main`: write the CHANGELOG section, tag `vX.Y.Z`, and update `docs/ROADMAP.md` (POLICY §8–9). Pushing the tag creates the GitHub Release automatically.

## Content conventions (quick reference — full rules in POLICY.md)

- **Vocabulary table:** `| German | English | Persian | Gender | Article | Plural | Cases |`
- **Verb table:** `| German | English | Persian | Präteritum | Perfekt | Auxiliary | Class | Frame | Example |`
- **Gender:** `Maskulin` \| `Feminin` \| `Neutral` \| `Plural`; the leading emoji (🔵/🔴/🟢/🟡) must match.
- **Class:** `reg.` \| `irr.` \| `reg. (sep)` \| `irr. (sep)` \| `refl.` — must match the Präteritum/Partizip shown.
- **Persian glosses:** Persian script only; no Latin letters glued to Persian tokens.
- **Cases column:** `—` unless there is an irregular note; never a full `[Nom][Akk][Dat][Gen]` stamp.
- **Grammar cards:** edit `<level>/flashcards/grammar-qa.md` (one `### question` heading + answer paragraph), then regenerate. Phrase cards come from the German/English/Persian tables in `<level>/phrases/*.md`. No TSV is hand-maintained any more.
- **New grammar/listening files:** follow the bilingual house style of the folder and keep them markdownlint-clean.

## Reporting issues

- Wrong German form, gloss, or schema violation → **Content correction** issue template.
- Validator/exporter/lint/CI problem → **Tool or CI issue** template.
- New topic, resource, or tooling idea → **Feature request** template.

For responsible disclosure of vulnerabilities, see [SECURITY.md](SECURITY.md).

## Code of conduct

This project follows the [Code of Conduct](CODE_OF_CONDUCT.md). By participating you agree to abide by it.

## Support

Need help studying with this repo? See [SUPPORT.md](SUPPORT.md) and the "How to study" section of [README.md](README.md).
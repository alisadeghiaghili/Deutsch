# Roadmap

Priority order. Do not start a later item while an earlier open P0 item remains.

## Done

| Version | Work |
| --------- | ------ |
| v0.2.0 | Policy, validator + blocking CI, critical linguistic fixes, renames, B2 index, legacy quarantine, README truthfulness |
| v0.3.0 | Per-level `resources.md` (A1–B2) with named books, DW URLs, YouTube series, podcasts |
| v0.3.1 | Listening drills separated from answer keys (S3) |
| v0.4.0 | Unified verb schema, `docs/SCHEMA.md`, TSV generated from Markdown |
| v0.5.0 | Exact-lemma dedupe (~1.9k rows), A1/A2 `Class` token parity, B2 stretch banner |
| v0.5.1 | Invented plural corrections (C2, 76 cells) |
| v0.6.0 | Blocking CI gates: validator + zero duplicates + TSV drift (P4+C5) |
| v0.7.0 | Critical audit fixes: B2 plural/lemma/case-stamp purge, verb class/auxiliary/frame corrections across all levels, new grammar files (Wechselpräpositionen A2, N-Deklination B1), B1 listening model texts + key (C9), B2 core vocabulary section, validator extensions, markdownlint cleanup |
| v0.8.0 | Upgrade wave: pytest tool suite + CI test job (P-none), reproducible Node build (committed lock, `npm ci`, fixed lint job), P5 generated grammar/phrases decks, `pyproject.toml` packaging, automated tag→Release workflow, site Browse page + missed-review mode + progress reset, C3 B2 stretch split, C10 B2 core expansion (33→137 rows), C8 DWDS spot-check script + report |

## Open

| ID | Work | Exit criteria |
| ---- | ------ | ---------------- |
| — | (none blocking) | — |

## Next — v0.9.x candidates

| ID | Work | Exit criteria |
| ---- | ------ | ---------------- |
| P6 | Per-level Anki `.apkg` packages (deck/tag structure) | One downloadable `.apkg` per level; imports cleanly into Anki 2.1.54+ |
| C11 | Verify the DWDS endpoint live; triage `--live` spot-check results | `docs/reports/dwds-spotcheck.md` shows VERIFIED/MISMATCH; mismatches fixed in the corpus |
| C12 | Audio pointers for listening drills (free DW audio per drill) | Each listening file links to a matching free audio source |

## Out of scope (for now)

- Hosted audio assets

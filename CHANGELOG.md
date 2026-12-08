# Changelog

All notable changes to this study corpus are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning follows SemVer as in `POLICY.md`.

## [Unreleased]

## [0.8.0] — upgrade wave: tests, generated decks, stretch split, release automation

### Added

- **Tool unit tests (`tests/`, pytest):** corpus validator, TSV/JSON exporters, drift gate, dedupe gate, DWDS spot-check, changelog extractor — 100+ cases; new `unit-tests` CI job; `npm test` and `npm run gates` run pytest; `pyproject.toml` pins the dev extra and pytest config
- **P5 — no hand-maintained decks:** `grammar-anki.tsv` is generated from `<level>/flashcards/grammar-qa.md` (migrated with `tools/migrate_qa_md.py`); `phrases-anki.tsv` is generated from the German/English/Persian tables in `<level>/phrases/*.md` (A1: 65, A2: 110, B1: 135, B2: 48 cards); the drift gate covers all four decks per level; generated decks carry the `Question/Answer` header the hand-made A2–B2 decks were missing
- **Release automation:** `release.yml` — pushing a `v*` tag creates the GitHub Release with notes extracted from CHANGELOG (`tools/extract_changelog.py` + tests)
- **C8 — DWDS spot-check:** `tools/dwds_spotcheck.py` + advisory report `docs/reports/dwds-spotcheck.md` (2,649 nouns with explicit plurals across A1–B2; offline check-list with DWDS links by default, optional `--live` mode with defensive response parsing — unknown shapes are never a silent pass)
- **Practice site:** Browse page (`app/browse.md`, `WordBrowser.vue`) — corpus-wide search over German/English/Persian with flexible umlaut matching, paging, RTL Persian column; trainers gain a "Review missed only" mode and a "Reset progress" button; home page advertises the browser
- Practice platform (MVP): `app/` VitePress site with vocabulary drills (article, plural) and verb drills (Präteritum, Perfekt) generated from the corpus tables; progress kept in `localStorage`; Anki-ready TSV export (practiced or missed-only) with deck/tag file headers
- `tools/export_json.py` — corpus Markdown → JSON decks for the practice platform (reuses `export_tsv.py` parsers)
- `pages.yml` workflow — builds the platform and deploys it to GitHub Pages
- Community & contribution docs: `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `SUPPORT.md`
- Pull-request template and issue templates (content correction, tool/CI issue, feature request)
- README links to the new community docs

### Changed

- **C3 — B2 core list stays B2-general:** C1-leaning stretch abstracts (345 rows, 12 categories) moved to `B2/vocabulary/stretch.md`; `words.md` keeps the core list (Alltag & Beruf + connectors) and core-only study statistics; exporters/JSON read core first, then stretch; validator and dedupe gate scan both files
- **C10 — B2 core vocabulary expansion:** Alltag & Beruf grows 33 → 137 rows (+104 verified rows across Bewerbung & Büro, Behörden & Anträge, Bildung & Lernen, Alltag & Konsum, Gesundheit & Körper, Gesellschaft & Umwelt); lemma collisions against the stretch list resolved; emoji/Gender/Article coherence enforced by the validator
- **Reproducible build:** `package-lock.json` committed (removed from `.gitignore`); CI and Pages use `npm ci`; the markdownlint job runs the packaged `npm run lint` script (the `npx markdownlint-cli` bin call did not exist)
- **Release process automated** (POLICY §1/§8/§9); CONTRIBUTING setup uses `npm ci` + `pip install -e ".[dev]"` and documents the pytest gate
- README: measured content size updated (B2 378 → 482 = 137 core + 345 stretch), four-gate description, practice-site links mention the browser

### Fixed

- `check_tsv_drift.py` now mirrors `export_level` (words + stretch), so the drift gate cannot pass a stale stretch export

## [0.7.0] — critical audit fixes

### Second-pass audit (deck/phrase/grammar/fact deep-dive)

- **CJK corruption removed (7 files):** repeated-CJK table rows in `infinitiv-mit-zu.md`; CJK-suffixed B1 lemma → `Bürogebäude` (Neutral); CJK inside Persian glosses (→ `افعال بازتابی`, `التزامی`, `گوش بده!`); CJK inside a German sentence (`zusammenfassen.md` → `reduziert`); CJK heading (`konjunktiv2-komplex.md` → `Ersatzformen`)
- **Arabic yā/kaf → Persian ی/ک:** A2 Anki deck (226 chars) + `partizip.md`, A1 `words.md`, `adjektivdeklination-erweitert.md`, A2 `dw`
- **Flashcard decks:** `die Erfolg`→`der`, `die Gepäckstück`/`die Vertrauen`/`die Bürgerrecht`→`das`, `die Tabletten`→`die Tablette`, `Medizinien`→`No plural`, missing tab in `entdecken` row, `sich`-verbs (beziehen/sorgen/freuen/bitten/verabschieden), `fehlen`/`stimmen` glosses, `aus dem Iran`, `nahm mit` (was `nehme mit`), modal Ersatzinfinitiv (können/müssen/sollen/dürfen — not `*gekonnt/*gemusst`), `sollen`/`dürfen`/`anrufen` → Irregular, duplicate cards removed, `die Junge/Lehrer/Vater` front-side articles → `der`, collapsed Back lines split, suffix examples fixed (`frei→die Freiheit` etc.), Konjunktiv I relabeled (indirect speech, not "شرطی اول"), `zum Hier essen`→`hier essen`, `Können Sie mir etwas empfehlen?`
- **Phrases:** `Ich entschuldige mich` (was `entschidy`), `Geld zurückhaben`, `mich zurückrufen` (Akk), `Gehaltsvorstellung` (Ihre), `im Bereich`/`mein letzter Angebotspreis`, `hiermit`→`بدین‌وسیله`, `Gibt es Nebenwirkungen?`, `Soll ich … einnehmen?`, `Das sehe ich auch so`, `Ich stimme voll und ganz zu`, `derselben Meinung`, `Awesome!` gloss, B1 German-column English replaced, phrase count corrected
- **Grammar:** `infinitiv-mit-zu.md` nonsense examples repaired + `um...zu` rule corrected (same subject, not different) + `vorschlagen` moved out of inseparable table + `lernen`+zu → `versprechen`+zu; `adjektivdeklination` rule refined (Akk Maskulin = -en); `praeteritum.md` `lesen`: `du lasest`/`ihr laset` (was `lasst`/`last`) + stray alef removed; `modalverben` singular-vowel-change rule corrected + `möchte` gloss; `n-deklination.md` `Manager` moved to exceptions (takes -s)
- **Facts:** `Löffel` (was `Schöffel`), `Kind` (was `Kindle`), `Qualität` (was `Qual`≠quality), `umlauts`, `Upsilon`/`Typ`, `Mainz`; Netzwerk/Erkundungen = Hueber, Aspekte neu = Klett; `Slow German` (Annik Rubens) de-conflated from DW's `Langsam gesprochene Nachrichten`; YouTube `/@dwlearngerman`; Coffee-Break URL; `Lernziele` (was `Lernzielle`); B2 resources Grundstufe framing
- **Validator:** CJK-character check, flashcard line-level stamp check, malformed-stamp variants (`[Dat] [Dat]`), mixed-script Persian+Latin adjacency check

### Added

- `A2/grammar/wechselpraepositionen.md` — dedicated two-way prepositions file (A2 core topic, previously only an Anki card)
- `B1/grammar/n-deklination.md` — N-Deklination (B1 exam topic, previously absent)
- `B1/listening/hoerverstehen-b1-loesungen.md` — model texts + answer key for all 12 B1 question packs (ROADMAP C9: usable without external audio)
- B2 vocabulary: new **Alltag & Beruf (B2 Core)** section (33 high-frequency exam nouns)
- B2 listening pointer note in `hoerverstehen-b1.md`
- Validator checks: lemma-article vs Gender coherence, full-case stamp ban, adjective-as-verb rows, Plural==lemma warning

### Fixed

- **B2 vocabulary:** 158 invented/misused plural cells → `—` or attested form (POLICY §2.2); 345 `Nom/Acc/Dat/Gen` case stamps removed (POLICY §3)
- **B2 vocabulary lemma articles:** `der Algorithmus`, `der Lohn`, `der Paragraph`, `das Interview`, `der Kolumnist`, `das Aquarell`, `das Gefängnis` (+ wrong tip line), `das Symptom`; `die Daten`/`die Schulden`/`die Fake News` → Gender `Plural` (Fake News emoji → 🟡)
- **B2 vocabulary glosses:** Synthese → تلفیق, Antithese → نقیض, Daten → داده‌ها; legend aligned with README gender emojis; study statistics recomputed (Total 398)
- **A1 verbs:** `hoffen` frame `auf+Dat` → `auf+Akk` (POLICY §2.4 cited the correct form); `antworten` frame extended to match its example; `backen` → `band/gebacken` (Class-consistent); `liegen` Persian gloss; `umsteigen` example; German closing quote
- **A2 verbs:** removed banned adjective-as-verb row `appetitlich` (POLICY §2.3); `neue Kleidung` example; duplicate `fühlen` row removed; `welken` → `verwelken` (ist verwelkt, gloss typo fixed); Quick Reference counts corrected (Total 149)
- **B1 verbs:** 39 cell fixes — class corrections (`verstehen`, `fliegen`, `schaffen`, `erschaffen`, `übertragen`, `vergleichen`, `unterscheiden`, `empfinden`, `genesen`, `erhalten`, `verschreiben` → `irr.`; `überlegen`, `überdenken`, `hinterfragen` inseparable `reg.`; `abschließen`, `vorschlagen`, `abhängen` → `irr. (sep)`), reflexive forms (`erholte sich`, `fühlte sich`), phrase Perfekt (`… gewesen`), `lernte`, lemma typos (`existieren`, `abbauen`, `Trost spenden`, `Grippe haben`), mixed-script gloss (`beruhen`), `komplizieren` → `erschwern` (unattested), `hat` → `habe` style normalization (11 rows)
- **B2 verbs:** wrong auxiliaries `genesen`/`sterben`/`wachsen`/`sinken`/`steigen` → `sein`; missing `(sep)` classes (14 rows); `vorbeugen` → `beugte vor`; `senden` → `gesandt`; `einwenden` → weak pair; `besinnen` → `habe mich besonnen`; broken rows repaired (`demonstrieren`, `verbreiten`); unattested verbs replaced (`vorausdenken` → `prognostizieren`, `parlamentarieren` → `abstimmen`, `oppositionieren` → `sich weigern`, `robotisieren` → `vernetzen`); `regieren` example article
- **B2 listening:** `Süddeutschland`, `mediterrane Kulturen`, `Mein Name`, Bearbeitung collocation, nested quotes
- **Quotes:** 46 German closing quotes normalized repo-wide (`„…"` → `„…“`)
- **Docs:** POLICY §4 aligned with actual level placement; SCHEMA stretch note corrected; README counts re-measured (exact); ROADMAP C6/C7/C9 closed
- **Anki decks:** forbidden `[Nom][Akk][Dat][Gen]` stamps removed from `A1/flashcards/anki-complete-deck.md` (4) and `A1/flashcards/vocabulary-flashcards.md` (24)
- **A1/A2/B1 vocabulary (audit phase 2):** ~2,300 case stamps (`[Nom] [Akk] [Dat] [Gen]`, `Akk, Dat, Gen`) removed; 198 legacy `Neutrum` gender cells → `Neutral` (POLICY §3); invented plurals → `—` (months, `Musik`, `Sport`, `Fußball`, `Blut`, `Kleidung`, `Post`, languages, directions, gerunds, activities); wrong genders fixed (`Grippe`, `Joggen`, `Diabetes`, `Fachwissen`, `Erdbeben`, `Theater`, `Staatsbürger`, `Ausländer`, `Geld`, `Einkommen`, `Darlehen`, `Reiseführer`, `Helikopter`, `Teller`); plural-only nouns → `Gender: Plural` + 🟡 (`Kopfschmerzen`, `Schmerzen`, `Ferien`, `Schulden`, `Schuhe`, `Jeans`, `Social Media`, …); corrupted Kindergarten row repaired; `Geschichte` → `die Geschichten`, `Erbe` → `die Erben`, `Bachelor` → `die Bachelors`, `Mal` → `die Male`, `Volumen` → `die Volumina`, `Mantel` → `die Mäntel`; B1 math rows `Geteilt`/`Gleich` (not nouns) → `Division`/`Gleichung`… then de-duplicated → `Differenz`; B1 gloss fixes (`Donner` → رعد, `Champagner` → شامپاین, `Mantel` → پالتو/بارانی); B1 `Visa` → `Visum`
- **B2 verbs:** `einwenden` weak pair, `besinnen` reflexive, `vorbeugen` → `beugte vor`, `senden` → `gesandt`, 14 missing `(sep)` classes, 5 wrong auxiliaries → `sein`, unattested verbs replaced (`vorausdenken`→`prognostizieren`, `parlamentarieren`→`abstimmen`, `oppositionieren`→`sich weigern`, `robotisieren`→`vernetzen`), broken rows repaired (`demonstrieren`, `verbreiten`), `regieren` example article
- **markdownlint (CI version 0.49.1):** blank-line fixes (MD022/032/058/028), table separator + empty-cell pipe normalization (MD060, ~8,300 cells), inline `markdownlint-disable MD010` in the four Anki deck files (tabs are required Anki content), emphasis-spacing fixes (MD037) — lint job now exits 0
- **Tooling:** `validate_corpus.py` — UTF-8 console output, `node_modules` excluded from link check, new checks (lemma article, case stamps, adjective-as-verb, plural-identity warning); `export_tsv.py` — non-verb tables (e.g. the A2 verb-types summary) no longer exported as verb rows
- Vocabulary/verb TSV decks regenerated from the corrected Markdown

## [0.6.0] — blocking corpus gates in CI

### Added

- `tools/check_tsv_drift.py` — fail when committed TSV ≠ fresh Markdown export
- CI job steps: duplicate-lemma check + TSV drift check (both blocking)
- npm scripts: `check:tsv`, `gates`

### Changed

- `tools/find_duplicates.py` exits 1 when any duplicate lemma remains
- CI workflow name for the validator job is now **Corpus gates**

## [0.5.1] — plural corrections

### Added

- `tools/flag_plurals.py` — heuristic flags for invented mass/abstract plurals
- `tools/fix_plurals.py` — high-confidence plural cell corrections

### Fixed

- 76 plural cells across A1–B2 (e.g. die Mute/Stolze/Wuten/Trauern/Glücke/Softwares/Medizinien → `—` or correct plural)
- `Bewusstsein` plural `die Bewusstseins` → `—`

## [0.5.0] — corpus depth cleanup

### Added

- `tools/find_duplicates.py` — report duplicate lemmas
- `tools/cleanup_v05.py` — dedupe helper used for this pass
- B2 vocabulary: **Stretch (C1-leaning abstracts)** banner before science/philosophy/politics blocks
- npm script `dedupe:check`

### Changed

- Removed **~1.9k** duplicate vocabulary rows (A2 padded the most); unique lemmas only
- A1/A2 verb `Regular`/`Irregular` cells renamed to unified `Class` (`reg.` / `irr.` / `(sep)`)
- Verb/vocab TSV regenerated from the cleaned Markdown
- README measured counts updated after dedupe

### Fixed

- Exact duplicate lemmas across A1–B2 vocabulary and verb tables

## [0.4.0] — unified schema and generated TSV

### Added

- `docs/SCHEMA.md` — single verb/vocab column contract for all levels
- `tools/export_tsv.py` — regenerate `vocabulary-anki.tsv` and `verbs-anki.tsv` from Markdown
- `tools/migrate_verb_schema.py` — one-shot B1/B2 verb header migration
- npm script `export:tsv`

### Changed

- B1 and B2 `vocabulary/verbs.md` migrated to the unified verb header (German → Class → Frame → Example)
- B2 `vocabulary/words.md` Gender cells use `Maskulin`/`Feminin`/`Neutral`; header notes stretch academic vocabulary
- All four levels’ vocabulary/verb TSV decks regenerated from Markdown (single source of truth)
- package version 0.4.0

### Fixed

- B1 separable/regular mislabels during migration (e.g. `zugeben` → `irr. (sep)`, `einräumen` → `reg. (sep)`, `laufen` → `irr.` + `sein`)

## [0.3.1] — listening drills without inline answers

### Added

- `tools/split_listening_answers.py` — moves `question → answer` lines into companion Lösungen files
- `A2/listening/hoerverstehen-a2-loesungen.md` (grouped by Übung)
- `B2/listening/hoerverstehen-b2-loesungen.md` (comprehension + Diktat models)

### Fixed

- A2/B2 listening drills no longer spoil answers next to questions
- A1 phone phrase Persian gloss and listening heading typo
- A2 post-office dialogue: Tracking-Nummer spelling

## [0.3.0] — study resources

### Added

- Level-matched `resources.md` for A1, A2, B1, B2 with named coursebooks, DW course URLs, YouTube series, and podcasts
- README study path points at those resource files first

### Changed

- Study guidance no longer ends at generic channel names

## [0.2.0] — quality foundation

### Added

- `POLICY.md` — linguistic accuracy, schema, level placement, resource, and release rules
- `docs/ROADMAP.md` — sequenced next work
- Data validator (`tools/validate_corpus.py`) and mechanical repair helper (`tools/fix_corpus.py`)
- `B2/B2.md` grammar index
- `legacy/README.md` quarantine map for superseded root drafts

### Fixed

- Unusable `B1/grammar/konjunktiv2-erweitert.md` rewritten with intact German examples
- Wrong infinitives and Präteritum forms across A1/A2/B1 verb tables and flashcards
- False separable/regular labels on prefix verbs
- Wrong article/gender pairs in flashcards and vocabulary tables
- Mixed-script Persian glosses (Latin suffixes glued to Persian stems)
- Listening filenames (A2 file named a1, B2 spelling typo)
- Dead B2 index back-links from B2 grammar files
- README path claims and size claims aligned with the tree

### Changed

- CI: required corpus validator job; internal offline link check; markdownlint without full rule disable
- Root duplicate drafts moved under `legacy/`

## [0.1.0] — prior state

- CEFR folders A1–B2 with vocabulary, grammar, phrases, listening, DW notes, flashcards
- Early non-blocking markdownlint/link workflow

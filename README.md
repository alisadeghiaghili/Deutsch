# Deutsch Lernen — German Study Notes for Persian Speakers (A1–B2)

<p align="center">
  <a href="https://github.com/alisadeghiaghili/learn-deutsch/actions/workflows/ci.yml"><img src="https://github.com/alisadeghiaghili/learn-deutsch/actions/workflows/ci.yml/badge.svg" alt="CI corpus gates"></a>
  <img src="https://img.shields.io/badge/CEFR-A1%E2%80%93B2-blue" alt="CEFR levels A1 to B2">
  <img src="https://img.shields.io/badge/glosses-EN%C2%B7FA-lightgrey" alt="English and Persian glosses">
  <img src="https://img.shields.io/badge/Anki-ready-brightgreen" alt="Anki flashcards ready to import">
  <img src="https://img.shields.io/badge/entries-%7E3%2C500%2B-orange" alt="About 3,500 vocabulary and verb entries">
  <a href="https://alisadeghiaghili.github.io/learn-deutsch/"><img src="https://img.shields.io/badge/live-practice%20site-2ea44f" alt="Live practice site"></a>
</p>

A complete, structured German course companion organized by CEFR level:
**2,900+ vocabulary entries, 590+ verb entries, 54 grammar topics, Anki flashcards,
listening drills, everyday phrases, and curated Deutsche-Welle study paths** —
every word glossed in English **and Persian**.

Built on one rule: **accuracy over volume**. A wrong article or verb form is worse
than a missing entry, so the whole corpus is checked by automated gates on every push.

Prefer drilling to reading? The same corpus powers a
[live practice site](https://alisadeghiaghili.github.io/learn-deutsch/) with vocabulary and
verb trainers (you type the articles, plurals, and forms yourself), a searchable
browser over the whole corpus, and one-click Anki export of your misses —
no account, no server, everything in the browser.

<h2 dir="rtl" align="right">راهنمای فارسی</h2>

<p dir="rtl" align="right">
این مخزن، جزوه‌های مطالعه‌ی زبان آلمانی از سطح <strong>A1 تا B2</strong> است؛ به‌ویژه برای
فارسی‌زبانانی که می‌خواهند آلمانی را منظم و درست یاد بگیرند. برای هر سطح:
</p>

<ul dir="rtl" align="right">
  <li><strong>واژگان و فعل‌ها</strong> با معنی انگلیسی و فارسی، جنسیت اسم (der/die/das) و شکل‌های کامل فعل</li>
  <li><strong>گرامر</strong> موضوع‌به‌موضوع (حرف اضافه، حالت‌ها، ساختار جمله، …) به همراه مثال</li>
  <li><strong>فلش‌کارت Anki</strong> آماده‌ی وارد کردن (فایل TSV با جداکننده Tab)</li>
  <li><strong>تمرین شنیداری (Hören)</strong> و <strong>عبارت‌های روزمره</strong></li>
  <li><strong>نقشه‌ی راه مطالعه‌ی رایگان:</strong> دوره‌های Deutsche Welle (<span dir="ltr">Nicos Weg</span>، <span dir="ltr">Deutschtrainer</span>)، کتاب‌ها، پادکست‌ها و کانال‌های معرفی‌شده در فایل <code>resources.md</code> هر سطح</li>
</ul>

<p dir="rtl" align="right">
<strong>تمرین آنلاین:</strong> <a href="https://alisadeghiaghili.github.io/learn-deutsch/">سایت تمرین زنده</a>
با تمرین‌های واژگان و فعل‌ها، جستجو در کل واژگان و خروجی Anki — بدون ثبت‌نام، مستقیم در مرورگر.
</p>

<p dir="rtl" align="right">
<strong>شروع سریع:</strong> پوشه‌ی سطح خود را باز کنید (مثلاً <a href="A1/"><span dir="ltr">A1/</span></a>) ←
فایل <a href="A1/resources.md"><span dir="ltr">A1/resources.md</span></a> را بخوانید ←
فلش‌کارت‌های <code>flashcards/</code> را در <span dir="ltr">Anki</span> وارد کنید ←
هفته‌ای یک دور طبق «برنامه‌ی هفتگی» پیش بروید.
</p>

## Table of contents

- [What's inside](#whats-inside)
- [Quick start](#quick-start)
- [Repository structure](#repository-structure)
- [Levels at a glance](#levels-at-a-glance)
- [Measured content size](#measured-content-size)
- [How to study (weekly loop)](#how-to-study-weekly-loop)
- [Anki flashcards](#anki-flashcards)
- [Table formats](#table-formats)
- [Quality guarantees](#quality-guarantees)
- [Contributing](#contributing)
- [Sources](#sources)
- [License and use](#license-and-use)
- [Author](#author)

## What's inside

| You get | Where | Notes |
| ------- | ----- | ----- |
| Thematic vocabulary lists | [`<level>/vocabulary/words.md`](A1/vocabulary/words.md) | German · English · Persian, with article, plural, and case notes |
| Verb tables with full forms | [`<level>/vocabulary/verbs.md`](A1/vocabulary/verbs.md) | Präteritum, Perfekt, auxiliary, separable/irregular class, example |
| Topic-by-topic grammar | [`<level>/grammar/`](A1/grammar/) | Articles, cases, sentence structure, Konjunktiv, Passiv, and more |
| Anki flashcards | [`<level>/flashcards/`](A1/flashcards/) | Import-ready TSV (vocabulary, verbs, grammar, phrases) |
| Listening practice | [`<level>/listening/`](A1/listening/) | Situations, dialogues, drills + answer keys |
| Everyday phrases | [`<level>/phrases/`](A1/phrases/) | Ready-to-use expressions with glosses |
| Free study resources | [`<level>/resources.md`](A1/resources.md) | Named DW courses, coursebooks, podcasts, YouTube series — no dead ends |
| Deutsche Welle maps | [`<level>/dw/`](A1/dw/) | What to watch and in which order at your level |

## Quick start

1. **Find your level.** Not sure? Take the free placement test on
   [DW Learn German](https://learngerman.dw.com/en/learn-german/s-9528), then open the
   matching folder (`A1/` … `B2/`).
2. **Read the level's [`resources.md`](A1/resources.md).** It maps the whole free study
   path: one coursebook spine, DW courses, podcasts, and a weekly loop.
3. **Import the Anki deck.** Open [`<level>/flashcards/`](A1/flashcards/), download the
   `.tsv` files, and import them into [Anki](https://apps.ankiweb.net/) with **Tab** as
   separator (instructions below).
4. **Study the grammar folder in order**, one topic per session, and check yourself with
   the grammar flashcards.

## Repository structure

```text
Deutsch/
├── A1/ … A2/ … B1/ … B2/
│   ├── vocabulary/     # words.md + verbs.md (+ stretch.md in B2)
│   ├── grammar/        # topic files (A1 also has vhs-a1-zielpunkte.md)
│   ├── flashcards/     # Markdown decks + Anki-importable TSV
│   ├── phrases/        # everyday expressions
│   ├── listening/      # comprehension / pronunciation
│   ├── dw/             # Deutsche Welle course pointers
│   └── resources.md    # curated books, courses, podcasts, weekly loop
├── B2/B2.md            # B2 grammar index
├── tools/              # corpus validator, TSV/JSON exporters, repair helpers
├── docs/               # SCHEMA.md (table contracts) + ROADMAP.md
├── legacy/             # superseded root drafts (do not study from these)
├── POLICY.md           # linguistic accuracy rules and release process
├── CHANGELOG.md        # what changed, when
└── README.md
```

## Levels at a glance

| Level | Start here | Highlights |
| ----- | ---------- | ---------- |
| **A1** | [`A1/resources.md`](A1/resources.md) | Articles and cases, present tense, W-questions, numbers, daily-routine vocabulary |
| **A2** | [`A2/resources.md`](A2/resources.md) | Perfekt and Präteritum, Nebensätze, Reflexivverben, Wechselpräpositionen, Passiv intro |
| **B1** | [`B1/resources.md`](B1/resources.md) | Konjunktiv II, Relativsätze, N-Deklination, Wortbildung, idioms, exam-oriented listening |
| **B2** | [`B2/B2.md`](B2/B2.md) | Complex Passiv and Konjunktiv, Stilistik, text structures, discussion language, formal letters |

## Measured content size

Approximate table data rows (vocabulary/verbs) and grammar file counts:

| Level | Vocabulary rows | Verb rows | Grammar files |
| ----- | ---------------: | --------: | ------------: |
| A1 | 692 | 105 | 22 |
| A2 | 748 | 149 | 11 |
| B1 | 1122 | 175 | 11 |
| B2 | 482 | 167 | 10 |

Counts are approximate (header/separator rows excluded). The B2 figure covers the
core list (137 rows in `words.md`) plus the stretch list (345 rows in
`stretch.md`). Prefer the files over this README if they disagree after a large
edit; re-run a row count before claiming new totals.

## How to study (weekly loop)

A sample loop that has worked for self-learners (each level's `resources.md` refines it):

1. **One DW episode** (e.g. Nicos Weg at your level) + its grammar page.
2. **20 new vocabulary items** → add them to Anki the same day.
3. **One grammar topic** from the level's `grammar/` folder, with its flashcards.
4. **One listening session** from `listening/` — first without text, then with.
5. **Weekend review:** Anki due cards + one phrase sheet from `phrases/`.

Advance to the next level only when the weekly loop feels stable, not when the folder
runs out.

## Anki flashcards

Each level's `flashcards/` folder contains TSV files:

| File | Content |
| ---- | ------- |
| `vocabulary-anki.tsv` | Words: front = German (with article), back = English + Persian + plural/example |
| `verbs-anki.tsv` | Verbs: full form sets (Präteritum/Perfekt/auxiliary/class) |
| `grammar-anki.tsv` | Rule cards (case tables, pronoun tables, endings) |
| `phrases-anki.tsv` | Everyday phrases with glosses |
| `*-flashcards.md` / `anki-complete-deck.md` | The same decks in readable Markdown |

**Import steps:**

1. Download the `.tsv` file (GitHub → file → download icon, or clone the repo).
2. Open Anki → **File → Import**.
3. Select the file and set the separator to **Tab**.
4. Map field 1 = Front, field 2 = Back → **Import**.

**Source of truth is the Markdown.** Vocabulary/verb TSV decks are generated;
regenerate them after editing Markdown:

```bash
python tools/export_tsv.py --root .
# or: npm run export:tsv
```

Grammar and phrase TSV decks are generated too (since v0.8.0): grammar cards
come from `<level>/flashcards/grammar-qa.md`, phrase cards from the
German/English/Persian tables in `<level>/phrases/`.
Full column contracts: [`docs/SCHEMA.md`](docs/SCHEMA.md).

## Table formats

Vocabulary rows:

| German | English | Persian | Gender | Article | Plural | Cases |
| ------ | ------- | ------- | ------ | ------- | ------ | ----- |

Verb rows:

| German | English | Persian | Präteritum | Perfekt | Auxiliary | Class | Frame | Example |
| ------ | ------- | ------- | ---------- | ------- | --------- | ----- | ----- | ------- |

`Class` is `reg.` / `irr.` / `reg. (sep)` / `irr. (sep)` / `refl.` and must match the
forms shown.

Gender colors used across the vocabulary files:
🔵 Maskulin · 🔴 Feminin · 🟢 Neutral · 🟡 Plural-only

## Quality guarantees

Every push and pull request runs four automated gates:

```bash
python tools/validate_corpus.py --root .   # corruption, script mixing, article/gender coherence, verb forms, links
python tools/find_duplicates.py .          # no duplicate lemmas
python tools/check_tsv_drift.py --root .   # TSV decks always match the Markdown source
python -m pytest                           # unit tests for the corpus tools
```

The linguistic rules behind these gates are written down in [`POLICY.md`](POLICY.md):
which sources are allowed, how CEFR placement is decided, and how corrections are
released. Content corrections are welcome through the
[issue templates](.github/ISSUE_TEMPLATE/).

## Contributing

Contributions, corrections, and issue reports are welcome — please read
[`CONTRIBUTING.md`](CONTRIBUTING.md) and [`POLICY.md`](POLICY.md) first.
Planned work lives in [`docs/ROADMAP.md`](docs/ROADMAP.md); history in
[`CHANGELOG.md`](CHANGELOG.md). Conduct, security, and support:
[`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md), [`SECURITY.md`](SECURITY.md),
[`SUPPORT.md`](SUPPORT.md).

## Sources

- Starten wir! A1–B2 (primary coursebook path)
- Hueber / official word lists
- Deutsche Welle: Nicos Weg, Deutsch warum nicht?
- Busuu, Duolingo, Memrise (supplementary)
- VHS A1 curriculum notes

## License and use

Personal study notes. Verify critical grammar against Duden or DWDS before exam use.

If this repo helps your German, a ⭐ helps other learners find it.

## Author

Made by [سید علی صادقی عقیلی](https://zil.ink/thedatascientist) ·
[Other profiles and links](https://linktr.ee/aliaghili)
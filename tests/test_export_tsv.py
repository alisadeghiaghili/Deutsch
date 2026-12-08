"""Tests for tools/export_tsv.py — Markdown table parsing and TSV rendering."""

from helpers import VERB_ROW, WORD_ROW, verbs_md, words_md, write

from export_tsv import (
    QA_FIELDS,
    WORD_FIELDS,
    article_from_lemma,
    gender_from_article,
    is_header,
    normalize_class,
    parse_grammar_qa,
    parse_phrases,
    parse_verbs,
    parse_words,
    parse_words_all,
    split_row,
    strip_emoji,
    write_tsv,
)


class TestSplitRow:
    def test_plain_row(self):
        assert split_row("| a | b | c |") == ["a", "b", "c"]

    def test_non_table_line(self):
        assert split_row("just text") is None
        assert split_row("") is None

    def test_separator_row(self):
        assert split_row("| --- | --- | --- |") is None
        assert split_row("| ------ | -------- |") is None

    def test_leading_emoji_kept(self):
        assert split_row("| 🔵 der Hund | dog |")[0] == "🔵 der Hund"


class TestHelpers:
    def test_is_header(self):
        assert is_header(["German", "English", "Persian"]) is True
        assert is_header(["Case", "Maskulin", "Feminin"]) is False

    def test_strip_emoji(self):
        assert strip_emoji("🔵 der Hund") == "der Hund"
        assert strip_emoji("⭐ die Prüfung") == "die Prüfung"
        assert strip_emoji("der Hund") == "der Hund"

    def test_article_from_lemma(self):
        assert article_from_lemma("der Hund") == ("Hund", "der")
        assert article_from_lemma("die Hypothese") == ("Hypothese", "die")
        assert article_from_lemma("das Experiment") == ("Experiment", "das")
        assert article_from_lemma("Hund") == ("Hund", "")

    def test_gender_from_article(self):
        assert gender_from_article("der") == "Maskulin"
        assert gender_from_article("die") == "Feminin"
        assert gender_from_article("das") == "Neutral"
        assert gender_from_article("") == ""


class TestNormalizeClass:
    def test_regular_variants(self):
        assert normalize_class("regular", "") == "reg."
        assert normalize_class("reg.", "machte") == "reg."
        assert normalize_class("ja", "machte") == "reg."

    def test_irregular_variants(self):
        assert normalize_class("irregular", "ging") == "irr."
        assert normalize_class("irr.", "ging") == "irr."

    def test_separable_kept(self):
        # "(sep)" survives; an ablaut stem still downgrades reg.→irr. (exporter rule)
        assert normalize_class("reg. (sep)", "kam") == "irr. (sep)"
        assert normalize_class("reg. (sep)", "machte") == "reg. (sep)"
        assert normalize_class("Irregular (sep)", "kam") == "irr. (sep)"

    def test_reg_with_irregular_stem_is_downgraded(self):
        # exporter must not label an ablaut stem as regular
        assert normalize_class("reg.", "kam") == "irr."
        assert normalize_class("reg.", "ging") == "irr."
        assert normalize_class("reg.", "machte") == "reg."


class TestParseWords:
    def test_parses_fixture_rows(self, tmp_path):
        path = write(tmp_path / "words.md", words_md())
        rows = parse_words(path)
        assert len(rows) == 2
        first = rows[0]
        assert first["German"] == "Hund"
        assert first["English"] == "dog"
        assert first["Persian"] == "سگ"
        assert first["Gender"] == "Maskulin"
        assert first["Article"] == "der"
        assert first["Plural"] == "die Hunde"
        assert first["Cases"] == "—"
        assert first["Example"] == "—"

    def test_missing_file_returns_empty(self, tmp_path):
        assert parse_words(tmp_path / "nope.md") == []

    def test_parse_words_all_appends_stretch(self, tmp_path):
        # ROADMAP C3: core words first, stretch.md appended when present
        write(tmp_path / "A1" / "vocabulary" / "words.md", words_md())
        assert len(parse_words_all(tmp_path, "A1")) == 2
        write(
            tmp_path / "A1" / "vocabulary" / "stretch.md",
            "| German | English | Persian | Gender | Article | Plural | Cases |\n"
            "| -------- | --------- | --------- | -------- | --------- | -------- | ------- |\n"
            "| 🔴 die These | thesis | تز | Feminin | die | die Thesen | — |\n",
        )
        rows = parse_words_all(tmp_path, "A1")
        assert len(rows) == 3
        assert rows[-1]["German"] == "These"

    def test_article_derived_from_lemma_when_cell_empty(self, tmp_path):
        text = words_md() + "| die Katze | cat | گربه | Feminin |  | die Katzen | — |\n"
        path = write(tmp_path / "words.md", text)
        rows = parse_words(path)
        assert rows[-1]["Article"] == "die"
        assert rows[-1]["Gender"] == "Feminin"


class TestParseVerbs:
    def test_parses_fixture_rows(self, tmp_path):
        path = write(tmp_path / "verbs.md", verbs_md())
        rows = parse_verbs(path)
        assert len(rows) == 2
        first = rows[0]
        assert first["German"] == "machen"
        assert first["Präteritum"] == "machte"
        assert first["Perfekt"] == "hat gemacht"
        assert first["Auxiliary"] == "haben"
        assert first["Class"] == "reg."
        assert first["Frame"] == "—"
        assert first["Example"] == "Ich mache."

    def test_verb_table_ignores_non_verb_header(self, tmp_path):
        # a vocabulary-style header in the same file must not become verb rows
        text = (
            "# Mischtabelle\n\n"
            "| German | English | Persian | Gender | Article | Plural | Cases |\n"
            "| -------- | --------- | --------- | -------- | --------- | -------- | ------- |\n"
            "| 🔵 der Hund | dog | سگ | Maskulin | der | die Hunde | — |\n"
        )
        path = write(tmp_path / "verbs.md", text)
        assert parse_verbs(path) == []

    def test_auxiliary_inferred_from_perfekt(self, tmp_path):
        text = (
            "| German | English | Persian | Präteritum | Perfekt | Auxiliary | Class | Frame | Example |\n"
            "| -------- | --------- | --------- | ------------ | --------- | ----------- | ------- | ------- | --------- |\n"
            "| gehen | go | رفتن | ging | ist gegangen |  | irr. | — | — |\n"
        )
        path = write(tmp_path / "verbs.md", text)
        rows = parse_verbs(path)
        assert rows[0]["Auxiliary"] == "sein"


class TestGrammarQa:
    """P5: grammar-anki.tsv is generated from grammar-qa.md (### + body)."""

    def test_parses_cards(self, tmp_path):
        path = write(
            tmp_path / "grammar-qa.md",
            "# Grammar Q/A\n\n"
            "<!-- comment -->\n\n"
            "## Cards\n\n"
            "### Artikel Tabelle\n\n"
            "der → den → dem → des\n\n"
            "### Konjugation\n\n"
            "ich -e, du -st\n",
        )
        rows = parse_grammar_qa(path)
        assert rows == [
            {"Question": "Artikel Tabelle", "Answer": "der → den → dem → des"},
            {"Question": "Konjugation", "Answer": "ich -e, du -st"},
        ]

    def test_multiline_answer_is_one_line(self, tmp_path):
        path = write(
            tmp_path / "grammar-qa.md",
            "### Frage\n\nerste Zeile\nzweite Zeile\n",
        )
        rows = parse_grammar_qa(path)
        assert rows[0]["Answer"] == "erste Zeile zweite Zeile"

    def test_empty_body_renders_dash(self, tmp_path):
        path = write(tmp_path / "grammar-qa.md", "### leer\n\n## Nächste Gruppe\n")
        rows = parse_grammar_qa(path)
        assert rows == [{"Question": "leer", "Answer": "—"}]

    def test_missing_file(self, tmp_path):
        assert parse_grammar_qa(tmp_path / "nope.md") == []


class TestParsePhrases:
    """P5: phrases-anki.tsv is generated from the phrases Markdown tables."""

    def test_german_first_table(self, tmp_path):
        path = write(
            tmp_path / "phrases.md",
            "| German | English | Persian |\n"
            "| -------- | --------- | -------- |\n"
            "| **Guten Morgen!** | Good morning! | صبح بخیر! |\n",
        )
        rows = parse_phrases(path)
        assert rows == [
            {"Question": "Guten Morgen!", "Answer": "صبح بخیر! (Good morning!)"}
        ]

    def test_english_first_and_number_columns(self, tmp_path):
        path = write(
            tmp_path / "phrases.md",
            "| # | German | English | Persian |\n"
            "| --- | -------- | --------- | -------- |\n"
            "| 1 | Hallo, hier spricht... | Hello, this is... | سلام، من ... هستم. |\n",
        )
        rows = parse_phrases(path)
        assert rows[0]["Question"] == "Hallo, hier spricht..."
        assert "(Hello, this is...)" in rows[0]["Answer"]

    def test_extra_note_column_appended(self, tmp_path):
        path = write(
            tmp_path / "phrases.md",
            "| German | English | Persian | When to Use |\n"
            "| -------- | --------- | --------- | ------------ |\n"
            "| Tschüss! | Bye! | خداحافظ! | Informal |\n",
        )
        rows = parse_phrases(path)
        assert rows[0]["Answer"] == "خداحافظ! (Bye!) - Informal"

    def test_persian_script_only_table_skipped(self, tmp_path):
        path = write(
            tmp_path / "phrases.md",
            "| آلمانی | انگلیسی | فارسی |\n"
            "| -------- | --------- | ------- |\n"
            "| **Tschüss!** | Bye! | خداحافظ! |\n",
        )
        assert parse_phrases(path) == []

    def test_duplicates_keep_first(self, tmp_path):
        path = write(
            tmp_path / "phrases.md",
            "| German | English | Persian |\n"
            "| -------- | --------- | -------- |\n"
            "| Hallo! | Hello! | سلام! |\n"
            "| hallo! | Hello! (dup) | سلام! |\n",
        )
        rows = parse_phrases(path)
        assert len(rows) == 1
        assert rows[0]["Question"] == "Hallo!"

    def test_table_reset_after_non_table_line(self, tmp_path):
        path = write(
            tmp_path / "phrases.md",
            "| German | English | Persian |\n"
            "| -------- | --------- | -------- |\n"
            "| Hallo! | Hello! | سلام! |\n"
            "\n## Next section\n\n"
            "| unrelated | table |\n"
            "| --- | --- |\n"
            "| a | b |\n",
        )
        rows = parse_phrases(path)
        assert len(rows) == 1

    def test_missing_file(self, tmp_path):
        assert parse_phrases(tmp_path / "nope.md") == []


class TestWriteTsv:
    def test_dry_run_writes_nothing(self, tmp_path, capsys):
        target = tmp_path / "out.tsv"
        write_tsv(target, [{"German": "Hund"}], WORD_FIELDS, dry=True)
        assert not target.exists()
        assert "DRY" in capsys.readouterr().out

    def test_writes_header_and_rows(self, tmp_path):
        target = tmp_path / "out.tsv"
        write_tsv(target, [{"German": "Hund", "English": "dog"}], ["German", "English"], dry=False)
        text = target.read_text(encoding="utf-8")
        assert text == "German\tEnglish\nHund\tdog\n"

    def test_tabs_in_cells_are_neutralized(self, tmp_path):
        target = tmp_path / "out.tsv"
        write_tsv(target, [{"German": "a\tb"}], ["German"], dry=False)
        assert target.read_text(encoding="utf-8") == "German\na b\n"
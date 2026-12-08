"""Tests for tools/validate_corpus.py — corruption, gender, verb-form, TSV, link checks."""

from pathlib import Path

from helpers import make_level, write

import validate_corpus as vc

# Sentinel path used by the text-level checks (they never read from disk).
write_stub = Path("stub.md")


class TestRowHelpers:
    def test_is_md_table_row(self):
        assert vc.is_md_table_row("| a | b | c |") is True
        assert vc.is_md_table_row("text") is False
        assert vc.is_md_table_row("| a |") is False  # fewer than 3 pipes

    def test_cells(self):
        assert vc.cells("| a | b | c |") == ["a", "b", "c"]


class TestCorruption:
    def _report(self):
        return vc.Report()

    def test_cjk_flagged(self):
        r = self._report()
        vc.check_text_corruption(write_stub, "反射 und 回头", r)
        assert any("CJK" in e for e in r.errors)

    def test_glued_persian_latin_flagged(self):
        r = self._report()
        vc.check_text_corruption(write_stub, "می‌کردdom", r)
        assert any("glued" in e for e in r.errors)

    def test_karden_flagged(self):
        r = self._report()
        vc.check_text_corruption(write_stub, "کرden", r)
        assert any("mixed-script" in e for e in r.errors)

    def test_clean_text_passes(self):
        r = self._report()
        vc.check_text_corruption(write_stub, "die Hypothese — فرضیه — hypothesis", r)
        assert r.errors == []


class TestKnownBadGerman:
    def test_bad_infinitive(self):
        r = vc.Report()
        vc.check_known_bad_german(write_stub, "| funktionen | work | کار |", r)
        assert any("funktionieren" in e for e in r.errors)

    def test_bad_gender_row(self):
        r = vc.Report()
        vc.check_known_bad_german(write_stub, "| die Fieber | fever | تب |", r)
        assert any("das Fieber" in e for e in r.errors)

    def test_clean_row_passes(self):
        r = vc.Report()
        vc.check_known_bad_german(write_stub, "| das Fieber | fever | تب |", r)
        assert r.errors == []


class TestVocabChecks:
    def test_emoji_gender_mismatch(self):
        r = vc.Report()
        vc.check_vocab_gender(
            write_stub, "| 🔴 der Hund | dog | سگ | Maskulin | der | die Hunde | — |", r
        )
        assert any("expects Feminin" in e for e in r.errors)

    def test_emoji_gender_match(self):
        r = vc.Report()
        vc.check_vocab_gender(
            write_stub, "| 🔵 der Hund | dog | سگ | Maskulin | der | die Hunde | — |", r
        )
        assert r.errors == []

    def test_lemma_article_contradiction(self):
        r = vc.Report()
        vc.check_vocab_lemma_article(
            write_stub, "| die Hund | dog | سگ | Maskulin | der | die Hunde | — |", r
        )
        assert any("contradicts" in e for e in r.errors)

    def test_lemma_article_ok(self):
        r = vc.Report()
        vc.check_vocab_lemma_article(
            write_stub, "| der Hund | dog | سگ | Maskulin | der | die Hunde | — |", r
        )
        assert r.errors == []

    def test_plural_identity_warns(self):
        r = vc.Report()
        vc.check_plural_identity(
            write_stub, "| 🔴 die Armut | poverty | فقر | Feminin | die | die Armut | — |", r
        )
        assert any("Plural cell equals lemma" in w for w in r.warnings)
        assert r.errors == []

    def test_adj_as_verb(self):
        r = vc.Report()
        vc.check_adj_as_verb(write_stub, "| appetitlich | tasty | — |", r)
        assert any("adjective-as-verb" in e for e in r.errors)


class TestVerbClass:
    def test_reg_with_irregular_stem(self):
        r = vc.Report()
        vc.check_verb_class_vs_form(
            write_stub,
            "| gehen | go | رفتن | ging | ist gegangen | sein | reg. | — | — |",
            r,
        )
        assert any("looks irregular" in e for e in r.errors)

    def test_reg_with_regular_stem(self):
        r = vc.Report()
        vc.check_verb_class_vs_form(
            write_stub,
            "| machen | make | انجام دادن | machte | hat gemacht | haben | reg. | — | — |",
            r,
        )
        assert r.errors == []


class TestCaseStamps:
    def test_full_stamp_detected(self):
        assert vc.is_full_case_stamp("Nom/Acc/Dat/Gen") is True
        assert vc.is_full_case_stamp("[Nom][Akk][Dat][Gen]") is True
        assert vc.is_full_case_stamp("Akk, Dat, Gen") is True

    def test_no_false_positive(self):
        assert vc.is_full_case_stamp("—") is False
        assert vc.is_full_case_stamp("[Akk]") is False

    def test_stamp_in_table_row(self):
        r = vc.Report()
        vc.check_cases_stamp(
            write_stub, "| 🔴 die Regel | rule | — | Feminin | die | — | Nom/Acc/Dat/Gen |", r
        )
        assert any("full-case stamp" in e for e in r.errors)

    def test_flashcard_line_stamp(self):
        r = vc.Report()
        text = "- Artikel: [Nom] [Akk] [Dat] [Gen] forms\n"
        vc.check_flashcard_stamp_lines(write_stub, text, r)
        assert any("banned" in e for e in r.errors)


class TestTsv:
    def test_valid_two_column_deck(self, tmp_path):
        r = vc.Report()
        p = write(tmp_path / "grammar-anki.tsv", "Question\tAnswer\nq1\ta1\n")
        vc.check_tsv(p, r)
        assert r.errors == []

    def test_vocab_needs_multi_column_header(self, tmp_path):
        r = vc.Report()
        p = write(tmp_path / "vocabulary-anki.tsv", "Question\tAnswer\nq1\ta1\n")
        vc.check_tsv(p, r)
        assert any("multi-column" in e for e in r.errors)

    def test_field_count_mismatch(self, tmp_path):
        r = vc.Report()
        # ragged rows within ±1 of the header are tolerated; far-off counts are errors
        p = write(
            tmp_path / "vocabulary-anki.tsv",
            "German\tEnglish\tPersian\tGender\nHund\tdog\n",
        )
        vc.check_tsv(p, r)
        assert any("field count" in e for e in r.errors)

    def test_ragged_row_within_one_is_tolerated(self, tmp_path):
        r = vc.Report()
        p = write(
            tmp_path / "vocabulary-anki.tsv",
            "German\tEnglish\tPersian\nHund\tdog\n",
        )
        vc.check_tsv(p, r)
        assert not any("field count" in e for e in r.errors)

    def test_mixed_script_in_tsv(self, tmp_path):
        r = vc.Report()
        p = write(tmp_path / "grammar-anki.tsv", "Question\tAnswer\nq\tمی‌کردdom\n")
        vc.check_tsv(p, r)
        assert r.errors

    def test_empty_tsv(self, tmp_path):
        r = vc.Report()
        p = write(tmp_path / "grammar-anki.tsv", "")
        vc.check_tsv(p, r)
        assert any("empty" in e for e in r.errors)


class TestListeningNames:
    def test_level_missing_in_name(self, tmp_path):
        r = vc.Report()
        write(tmp_path / "A1" / "listening" / "dialog.md", "# Dialog\n")
        vc.check_listening_names(tmp_path, r)
        assert any("does not mention level" in e for e in r.errors)

    def test_typo_hoerversthen(self, tmp_path):
        r = vc.Report()
        write(tmp_path / "A1" / "listening" / "hoerversthen-a1.md", "# x\n")
        vc.check_listening_names(tmp_path, r)
        assert any("hoerverstehen" in e for e in r.errors)

    def test_correct_name_passes(self, tmp_path):
        r = vc.Report()
        write(tmp_path / "A1" / "listening" / "hoerverstehen-a1.md", "# x\n")
        vc.check_listening_names(tmp_path, r)
        assert r.errors == []


class TestInternalLinks:
    def test_broken_relative_link(self, tmp_path):
        r = vc.Report()
        write(tmp_path / "a.md", "# a\n\n[go](missing-file.md)\n")
        vc.check_internal_links(tmp_path, r)
        assert any("broken internal link" in e for e in r.errors)

    def test_existing_link_ok(self, tmp_path):
        r = vc.Report()
        write(tmp_path / "a.md", "# a\n\n[go](sub/b.md)\n")
        write(tmp_path / "sub" / "b.md", "# b\n")
        vc.check_internal_links(tmp_path, r)
        assert r.errors == []

    def test_external_and_anchor_skipped(self, tmp_path):
        r = vc.Report()
        write(
            tmp_path / "a.md",
            "# a\n\n[web](https://example.com/x)\n[anchor](#section)\n",
        )
        vc.check_internal_links(tmp_path, r)
        assert r.errors == []


class TestMain:
    def test_clean_root_passes(self, tmp_path):
        make_level(tmp_path, "A1")
        assert vc.main(["--root", str(tmp_path)]) == 0

    def test_corrupt_root_fails(self, tmp_path):
        make_level(tmp_path, "A1")
        write(tmp_path / "A1" / "grammar" / "bad.md", "# bad\n\n反射 corruption\n")
        assert vc.main(["--root", str(tmp_path)]) == 1

    def test_warn_only_passes(self, tmp_path):
        make_level(tmp_path, "A1")
        write(tmp_path / "A1" / "grammar" / "bad.md", "# bad\n\n反射 corruption\n")
        assert vc.main(["--root", str(tmp_path), "--warn-only"]) == 0
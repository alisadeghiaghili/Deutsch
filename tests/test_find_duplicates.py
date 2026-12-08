"""Tests for tools/find_duplicates.py — lemma normalization and duplicate scan."""

from helpers import VERB_ROW, verbs_md, write

from find_duplicates import lemma_of, scan


class TestLemmaOf:
    def test_strips_emoji_and_article(self):
        assert lemma_of("🔵 der Hund") == "hund"
        assert lemma_of("die Hypothese") == "hypothese"
        assert lemma_of("🟢 das Experiment") == "experiment"

    def test_strips_adjective_marker(self):
        assert lemma_of("der Hund (Adj.)") == "hund"

    def test_strips_reflexive_marker(self):
        # the trailing "(sich)" marker is dropped; a leading "sich" stays part of the lemma
        assert lemma_of("sich freuen (sich)") == "sich freuen"
        assert lemma_of("die Freude (sich)") == "freude"

    def test_case_insensitive(self):
        assert lemma_of("Der Hund") == lemma_of("der hund")


class TestScan:
    def test_finds_exact_duplicates(self, tmp_path):
        path = write(
            tmp_path / "words.md",
            "| German | English | Persian | Gender | Article | Plural | Cases |\n"
            "| -------- | --------- | --------- | -------- | --------- | -------- | ------- |\n"
            "| der Hund | dog | سگ | Maskulin | der | die Hunde | — |\n"
            "| die Katze | cat | گربه | Feminin | die | die Katzen | — |\n"
            "| der Hund | dog | سگ | Maskulin | der | die Hunde | — |\n",
        )
        dups = scan(path)
        assert "hund" in dups
        assert len(dups["hund"]) == 2
        assert "katze" not in dups

    def test_article_does_not_create_duplicate(self, tmp_path):
        path = write(
            tmp_path / "words.md",
            "| German | English | Persian | Gender | Article | Plural | Cases |\n"
            "| -------- | --------- | --------- | -------- | --------- | -------- | ------- |\n"
            "| der Hund | dog | سگ | Maskulin | der | die Hunde | — |\n"
            "| die Hunde | dogs | — | — | — | — | — |\n",
        )
        # "die Hunde" normalizes to "hunde" (plural lemma), distinct from "hund"
        assert scan(path) == {}

    def test_no_header_means_no_rows(self, tmp_path):
        path = write(tmp_path / "words.md", "| der Hund | dog | سگ |\n")
        assert scan(path) == {}

    def test_real_verb_table_clean(self, tmp_path):
        path = write(tmp_path / "verbs.md", verbs_md())
        assert scan(path) == {}
        # sanity: fixture actually contains rows
        assert VERB_ROW in verbs_md()
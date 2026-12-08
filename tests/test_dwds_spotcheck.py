"""Tests for tools/dwds_spotcheck.py — noun collection and report rendering."""

from helpers import write

from dwds_spotcheck import collect_nouns, lookup_url, render_report

WORDS_WITH_PLURALS = (
    "| German | English | Persian | Gender | Article | Plural | Cases |\n"
    "| -------- | --------- | --------- | -------- | --------- | -------- | ------- |\n"
    "| 🔵 der Hund | dog | سگ | Maskulin | der | die Hunde | — |\n"
    "| 🔴 die Katze | cat | گربه | Feminin | die | — | — |\n"
    "| 💡 tip line is skipped | — | — | — | — | — | — |\n"
)


class TestCollectNouns:
    def test_only_plural_rows_collected(self, tmp_path):
        write(tmp_path / "B2" / "vocabulary" / "words.md", WORDS_WITH_PLURALS)
        rows = collect_nouns(tmp_path, ("B2",))
        assert len(rows) == 1
        assert rows[0].lemma == "Hund"
        assert rows[0].plural == "die Hunde"
        assert rows[0].article == "der"
        assert rows[0].level == "B2"
        assert rows[0].source == "B2/vocabulary/words.md"

    def test_stretch_file_included(self, tmp_path):
        write(tmp_path / "B2" / "vocabulary" / "stretch.md", WORDS_WITH_PLURALS)
        rows = collect_nouns(tmp_path, ("B2",))
        assert len(rows) == 1

    def test_missing_files_no_crash(self, tmp_path):
        assert collect_nouns(tmp_path, ("A1", "B2")) == []


class TestLookupUrl:
    def test_encodes_lemma(self):
        url = lookup_url("https://x.example/w?q={lemma}", "die Katze")
        assert url == "https://x.example/w?q=die%20Katze"


class TestRenderReport:
    def test_renders_table_and_summary(self):
        from dwds_spotcheck import NounRow

        rows = [NounRow("B2", "B2/vocabulary/words.md", 3, "Hund", "der", "Maskulin", "die Hunde")]
        out = render_report(rows, {}, "https://x.example/w?q={lemma}", live=False)
        assert "Nouns checked: **1**" in out
        assert "| Hund | B2 |" in out
        assert "PENDING" in out
        assert "https://x.example/w?q=Hund" in out

    def test_status_detail_shown(self):
        from dwds_spotcheck import NounRow

        rows = [NounRow("B1", "B1/vocabulary/words.md", 2, "Tier", "das", "Neutral", "die Tiere")]
        out = render_report(rows, {"Tier": ("UNVERIFIED", "request failed: Timeout")}, "t{lemma}", live=True)
        assert "UNVERIFIED — request failed: Timeout" in out
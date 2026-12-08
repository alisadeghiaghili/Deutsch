"""Tests for tools/check_tsv_drift.py — sync detection between Markdown and TSV."""

from helpers import make_level, write

from check_tsv_drift import main, render
from export_tsv import (
    QA_FIELDS,
    VERB_FIELDS,
    WORD_FIELDS,
    parse_grammar_qa,
    parse_phrases_dir,
    parse_verbs,
    parse_words,
)

GRAMMAR_QA_MD = "# Grammar Q/A\n\n## Cards\n\n### Frage eins\n\nAntwort eins\n"

PHRASES_MD = (
    "# Phrasen\n\n"
    "| German | English | Persian |\n"
    "| -------- | --------- | -------- |\n"
    "| Hallo! | Hello! | سلام! |\n"
)


class TestRender:
    def test_header_and_rows(self):
        out = render([{"German": "Hund", "English": "dog"}], ["German", "English"])
        assert out == "German\tEnglish\nHund\tdog\n"

    def test_missing_keys_render_empty(self):
        assert render([{}], ["German"]) == "German\n\n"


def _sync_all_levels(root):
    """Write words/verbs/grammar/phrases Markdown plus matching TSVs, all levels."""
    for level in ("A1", "A2", "B1", "B2"):
        make_level(root, level)
        words_md = root / level / "vocabulary" / "words.md"
        verbs_md = root / level / "vocabulary" / "verbs.md"
        write(
            root / level / "flashcards" / "vocabulary-anki.tsv",
            render(parse_words(words_md), WORD_FIELDS),
        )
        write(
            root / level / "flashcards" / "verbs-anki.tsv",
            render(parse_verbs(verbs_md), VERB_FIELDS),
        )
        grammar_md = write(root / level / "flashcards" / "grammar-qa.md", GRAMMAR_QA_MD)
        write(
            root / level / "flashcards" / "grammar-anki.tsv",
            render(parse_grammar_qa(grammar_md), QA_FIELDS),
        )
        phrases_md = write(root / level / "phrases" / "alltagsphrasen.md", PHRASES_MD)
        write(
            root / level / "flashcards" / "phrases-anki.tsv",
            render(parse_phrases_dir(root, level), QA_FIELDS),
        )


class TestMain:
    def test_synced_corpus_passes(self, tmp_path):
        _sync_all_levels(tmp_path)
        assert main(["--root", str(tmp_path)]) == 0

    def test_edited_tsv_is_drift(self, tmp_path):
        _sync_all_levels(tmp_path)
        tsv = tmp_path / "A1" / "flashcards" / "vocabulary-anki.tsv"
        tsv.write_text(
            tsv.read_text(encoding="utf-8") + "Hund\tdog\tسگ\tMaskulin\tder\t—\t—\t—\n",
            encoding="utf-8",
        )
        assert main(["--root", str(tmp_path)]) == 1

    def test_missing_tsv_is_drift(self, tmp_path):
        _sync_all_levels(tmp_path)
        (tmp_path / "A2" / "flashcards" / "verbs-anki.tsv").unlink()
        assert main(["--root", str(tmp_path)]) == 1

    def test_missing_markdown_is_drift(self, tmp_path):
        _sync_all_levels(tmp_path)
        (tmp_path / "B1" / "vocabulary" / "words.md").unlink()
        assert main(["--root", str(tmp_path)]) == 1

    def test_grammar_markdown_edit_is_drift(self, tmp_path):
        _sync_all_levels(tmp_path)
        write(tmp_path / "A1" / "flashcards" / "grammar-qa.md", GRAMMAR_QA_MD + "\n### Frage zwei\n\nAntwort zwei\n")
        assert main(["--root", str(tmp_path)]) == 1

    def test_phrases_markdown_edit_is_drift(self, tmp_path):
        _sync_all_levels(tmp_path)
        write(
            tmp_path / "A1" / "phrases" / "alltagsphrasen.md",
            PHRASES_MD + "| Tschüss! | Bye! | خداحافظ! |\n",
        )
        assert main(["--root", str(tmp_path)]) == 1

    def test_missing_grammar_source_is_drift(self, tmp_path):
        _sync_all_levels(tmp_path)
        (tmp_path / "A1" / "flashcards" / "grammar-qa.md").unlink()
        assert main(["--root", str(tmp_path)]) == 1
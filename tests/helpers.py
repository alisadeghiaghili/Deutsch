"""Fixture builders for corpus-tool tests (tiny synthetic mini-corpus)."""

from pathlib import Path

WORDS_HEADER = (
    "| German | English | Persian | Gender | Article | Plural | Cases |\n"
    "| -------- | --------- | --------- | -------- | --------- | -------- | ------- |\n"
)

VERBS_HEADER = (
    "| German | English | Persian | Präteritum | Perfekt | Auxiliary | Class | Frame | Example |\n"
    "| -------- | --------- | --------- | ------------ | --------- | ----------- | ------- | ------- | --------- |\n"
)

WORD_ROW = "| 🔵 der Hund | dog | سگ | Maskulin | der | die Hunde | — |\n"
WORD_ROW_2 = "| 🔴 die Katze | cat | گربه | Feminin | die | die Katzen | — |\n"
VERB_ROW = "| machen | make | انجام دادن | machte | hat gemacht | haben | reg. | — | Ich mache. |\n"
VERB_ROW_2 = "| gehen | go | رفتن | ging | ist gegangen | sein | irr. | — | Ich gehe. |\n"


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def words_md(extra: str = "") -> str:
    return "# Wörter\n\n" + WORDS_HEADER + WORD_ROW + WORD_ROW_2 + extra


def verbs_md(extra: str = "") -> str:
    return "# Verben\n\n" + VERBS_HEADER + VERB_ROW + VERB_ROW_2 + extra


def make_level(root: Path, level: str = "A1") -> None:
    """Create a minimal but fully consistent <root>/<level> corpus tree."""
    write(root / level / "vocabulary" / "words.md", words_md())
    write(root / level / "vocabulary" / "verbs.md", verbs_md())
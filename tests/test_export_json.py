"""Tests for tools/export_json.py — JSON deck projection for the practice site."""

import json

from helpers import make_level, write

from export_json import clean, export_level, project


class TestClean:
    def test_collapses_whitespace(self):
        assert clean("a  b\tc\nd") == "a b c d"

    def test_none_becomes_empty(self):
        assert clean(None) == ""


class TestProject:
    def test_maps_keys_and_cleans(self):
        row = {"German": "der Hund", "English": " dog "}
        out = project(row, {"de": "German", "en": "English"})
        assert out == {"de": "der Hund", "en": "dog"}


class TestExportLevel:
    def test_writes_level_json(self, tmp_path):
        make_level(tmp_path, "A1")
        out_dir = tmp_path / "data"
        rc = export_level(tmp_path, "A1", out_dir)
        assert rc == 0
        payload = json.loads((out_dir / "A1.json").read_text(encoding="utf-8"))
        assert payload["level"] == "A1"
        assert len(payload["words"]) == 2
        assert len(payload["verbs"]) == 2
        first_word = payload["words"][0]
        assert set(first_word) == {"de", "en", "fa", "gender", "article", "plural", "cases"}
        first_verb = payload["verbs"][0]
        assert set(first_verb) == {
            "de", "en", "fa", "praeteritum", "perfekt", "aux", "class", "frame", "example",
        }

    def test_missing_sources_fails(self, tmp_path):
        assert export_level(tmp_path, "A1", tmp_path / "data") == 1
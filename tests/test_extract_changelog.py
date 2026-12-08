"""Tests for tools/extract_changelog.py — release-notes extraction."""

import pytest

from extract_changelog import extract

CHANGELOG = """# Changelog

## [Unreleased]

### Added

- nothing yet

## [0.8.0] — upgrade wave

### Added

- tests

### Fixed

- bugs

## [0.7.0] — critical audit fixes

### Fixed

- old stuff
"""


class TestExtract:
    def test_extracts_section_body(self):
        out = extract(CHANGELOG, "0.8.0")
        assert out.startswith("## [0.8.0] — upgrade wave")
        assert "- tests" in out
        assert "- bugs" in out
        assert "old stuff" not in out
        assert "nothing yet" not in out

    def test_unknown_version_raises(self):
        with pytest.raises(KeyError):
            extract(CHANGELOG, "9.9.9")

    def test_unreleased_section(self):
        out = extract(CHANGELOG, "Unreleased")
        assert "- nothing yet" in out
        assert "- tests" not in out

    def test_section_without_title(self):
        text = "## [1.0.0]\n\n- first\n"
        assert extract(text, "1.0.0") == "## [1.0.0]\n\n- first\n"
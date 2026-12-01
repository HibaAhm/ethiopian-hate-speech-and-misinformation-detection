"""Tests for normalization and script detection."""

import pytest

from ehsmd.preprocessing import detect_script, normalize_text


def test_normalize_removes_zero_width_space_and_collapses_whitespace() -> None:
    assert normalize_text("ሰላም\u200b") == "ሰላም"
    assert normalize_text("Akkam   jirta") == "Akkam jirta"


def test_normalize_keeps_ethiopic_punctuation() -> None:
    assert normalize_text("ሰላም።") == "ሰላም።"


def test_script_detection_distinguishes_ethiopic_latin_and_mixed() -> None:
    assert detect_script("ሰላም").label == "ethiopic"
    assert detect_script("Akkam").label == "latin"
    assert detect_script("Hello ሰላም").label == "mixed"
    assert detect_script("123").label == "other"


def test_normalize_rejects_non_strings() -> None:
    with pytest.raises(TypeError):
        normalize_text(None)  # type: ignore[arg-type]

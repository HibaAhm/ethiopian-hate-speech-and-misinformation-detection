"""Tests for metric calculation on caller-supplied labels."""

import pytest

from ehsmd.evaluation import macro_f1


def test_macro_f1_averages_per_label_scores() -> None:
    score = macro_f1(
        ["a", "a", "b", "b"],
        ["a", "b", "b", "b"],
        ["a", "b"],
    )
    assert score == pytest.approx(11 / 15)


def test_macro_f1_rejects_unknown_or_empty_input() -> None:
    with pytest.raises(ValueError):
        macro_f1([], [], ["a"])
    with pytest.raises(ValueError, match="outside"):
        macro_f1(["a"], ["c"], ["a", "b"])

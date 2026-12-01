"""Tests for the training gate."""

import json
from pathlib import Path

from ehsmd.config import load_config
from ehsmd.training import TrainingBlocked, assert_can_train, training_is_allowed


def _write_report(root: Path, report: dict) -> Path:
    config = load_config()
    path = root / config["paths"]["validation_report"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report), encoding="utf-8")
    return path


def _passing_report() -> dict:
    return {
        "status": "passed",
        "annotation_complete": True,
        "dataset_id": "gate-fixture",
        "approved_by": "supervisor",
        "agreement": {"metric": "cohen_kappa", "value": 0.8, "minimum": 0.7},
        "label_audit": {"invalid_records": 0, "missing_labels": 0},
        "split_audit": {"leakage_checked": True},
    }


def test_missing_report_blocks_training(tmp_path: Path) -> None:
    config = load_config()
    assert training_is_allowed(tmp_path / "missing.json") is False
    config["training"]["enabled"] = True
    try:
        assert_can_train(config, tmp_path)
    except TrainingBlocked as exc:
        assert "validation" in str(exc)
    else:
        raise AssertionError("training should stay blocked without a report")


def test_disabled_flag_blocks_training_even_with_a_report(tmp_path: Path) -> None:
    config = load_config()
    _write_report(tmp_path, _passing_report())
    config["training"]["enabled"] = False
    try:
        assert_can_train(config, tmp_path)
    except TrainingBlocked as exc:
        assert "disabled" in str(exc)
    else:
        raise AssertionError("training.enabled false should block training")


def test_report_must_meet_its_own_agreement_minimum(tmp_path: Path) -> None:
    report = _passing_report()
    report["agreement"]["value"] = 0.5
    path = _write_report(tmp_path, report)
    assert training_is_allowed(path) is False

    report["agreement"]["value"] = 0.8
    path.write_text(json.dumps(report), encoding="utf-8")
    config = load_config()
    config["training"]["enabled"] = True
    assert training_is_allowed(path) is True
    assert_can_train(config, tmp_path)

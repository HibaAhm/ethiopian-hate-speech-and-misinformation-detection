"""Decide whether training is allowed to start.

The gate reads a validation report produced by a later phase. This module does
not create that report and does not compute agreement from a dataset.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class TrainingBlocked(RuntimeError):
    """Raised when training is disabled or dataset validation has not passed."""


def training_is_allowed(report_path: Path) -> bool:
    """Return whether ``report_path`` describes a completed, passing audit.

    A missing file returns ``False``. The report must be produced by the
    validation phase. Do not hand-write ``status: passed``.
    """
    report = _read_report(report_path)
    if report is None:
        return False
    if report.get("status") != "passed" or report.get("annotation_complete") is not True:
        return False
    if not str(report.get("dataset_id", "")).strip() or not str(report.get("approved_by", "")).strip():
        return False

    agreement = report.get("agreement")
    if not isinstance(agreement, dict):
        return False
    if not {"metric", "value", "minimum"} <= set(agreement):
        return False
    try:
        if float(agreement["value"]) < float(agreement["minimum"]):
            return False
    except (TypeError, ValueError):
        return False

    label_audit = report.get("label_audit")
    split_audit = report.get("split_audit")
    if not isinstance(label_audit, dict) or not isinstance(split_audit, dict):
        return False
    if label_audit.get("invalid_records") != 0 or label_audit.get("missing_labels") != 0:
        return False
    if split_audit.get("leakage_checked") is not True:
        return False
    return True


def assert_can_train(config: dict[str, Any], root: Path) -> None:
    """Raise ``TrainingBlocked`` unless config and the validation report agree.

    Both conditions are required. Setting ``training.enabled`` alone does not
    open the gate while ``require_validation_report`` is true.
    """
    training = config.get("training", {})
    if training.get("enabled") is not True:
        raise TrainingBlocked("Training is disabled in configs/config.yaml.")

    if training.get("require_validation_report", True):
        report_path = root / config["paths"]["validation_report"]
        if not training_is_allowed(report_path):
            raise TrainingBlocked(
                "Training is blocked until annotation and dataset validation pass. "
                "See docs/implementation_plan.md."
            )


def _read_report(report_path: Path) -> dict[str, Any] | None:
    if not report_path.is_file():
        return None
    with report_path.open(encoding="utf-8") as handle:
        loaded = json.load(handle)
    if not isinstance(loaded, dict):
        return None
    return loaded

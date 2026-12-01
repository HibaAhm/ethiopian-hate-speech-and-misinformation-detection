"""Colab entry for fine-tuning on the prepared public datasets.

Run this only after ``data/validation/report.json`` passes the training gate
and ``training.enabled`` is set by the group. This file does not fit a model
and does not record scores.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from ehsmd.config import load_config, project_root  # noqa: E402
from ehsmd.training import assert_can_train  # noqa: E402


def main() -> None:
    """Stop unless annotation and dataset validation have passed."""
    root = project_root()
    assert_can_train(load_config(), root)
    raise RuntimeError(
        "The gate is open, but the fine-tuning loop is not implemented in this checkout. "
        "Add the Colab training cells only against the processed JSONL files."
    )


if __name__ == "__main__":
    main()

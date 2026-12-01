"""Prediction service used by FastAPI and Streamlit."""

from __future__ import annotations

from typing import Any

from ehsmd.config import load_config


class ModelUnavailable(RuntimeError):
    """Raised when no validated checkpoint is available for a task."""


def predict(text: str, task: str, language: str | None = None) -> dict[str, Any]:
    """Score ``text`` for ``task``.

    The current implementation always refuses. A later phase may load the
    checkpoint named by ``models.selected`` after the training gate has passed.
    """
    del text, language
    config = load_config()
    if task not in config["tasks"]:
        raise ModelUnavailable(f"Unknown task: {task}")
    if config["models"].get("selected") is None:
        raise ModelUnavailable(
            "No model is available. Annotation, dataset validation, and training have not been completed."
        )
    raise ModelUnavailable(
        "A model id is configured, but inference is not implemented in this phase."
    )

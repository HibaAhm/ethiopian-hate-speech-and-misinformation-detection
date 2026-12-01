"""Placeholder for SHAP and LIME runs against a saved checkpoint."""

from __future__ import annotations


class ExplainabilityUnavailable(RuntimeError):
    """Raised because no checkpoint can be explained in this phase."""


def explain_prediction(text: str, task: str, checkpoint: str | None = None) -> dict[str, object]:
    """Explain one prediction.

    The arguments are accepted so later callers keep a stable signature.
    A checkpoint path does not enable this function until the explainability
    phase implements it against a validated model.
    """
    del text, task
    if not checkpoint:
        raise ExplainabilityUnavailable(
            "No model checkpoint is registered. Explainability is unavailable."
        )
    raise ExplainabilityUnavailable(
        "Explainability is not implemented. SHAP and LIME run only after a validated checkpoint exists."
    )

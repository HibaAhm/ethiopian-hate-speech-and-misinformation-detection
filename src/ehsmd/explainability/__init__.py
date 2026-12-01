"""Explainability interface.

SHAP and LIME are dependencies of a later phase. Nothing in this package loads
those libraries or writes an explanation file yet.
"""

from ehsmd.explainability.interface import ExplainabilityUnavailable, explain_prediction

__all__ = ["ExplainabilityUnavailable", "explain_prediction"]

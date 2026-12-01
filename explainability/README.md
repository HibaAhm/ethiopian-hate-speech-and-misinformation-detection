# Explainability artifacts

SHAP and LIME outputs will be written to `outputs/` after a validated checkpoint exists.

The callable interface is `ehsmd.explainability.explain_prediction`. It raises `ExplainabilityUnavailable` in this phase, including when a checkpoint path is passed in, because the explanation code is not implemented yet.

Git ignores files under `outputs/`.

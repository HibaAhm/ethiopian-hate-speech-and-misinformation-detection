"""Classification scores computed from caller-supplied labels.

Macro-F1 is the planned primary metric because the three tasks are likely to
be imbalanced. A score returned here is only as meaningful as the arrays
passed in. It is not an evaluation of this project.
"""

from __future__ import annotations


def macro_f1(y_true: list[str], y_pred: list[str], labels: list[str]) -> float:
    """Return the unweighted mean of per-label F1 scores.

    Labels with no gold support still contribute a defined F1: precision and
    recall are 0 when their denominators are 0, and F1 is 0 when both are 0.
    Predictions outside ``labels`` are rejected rather than silently scored.
    """
    if not labels:
        raise ValueError("labels must not be empty")
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have the same length")
    if not y_true:
        raise ValueError("y_true must not be empty")

    allowed = set(labels)
    unknown = sorted(set(y_true).union(y_pred) - allowed)
    if unknown:
        raise ValueError(f"labels outside the label set: {', '.join(unknown)}")

    f1_scores: list[float] = []
    for label in labels:
        tp = sum(gold == label and pred == label for gold, pred in zip(y_true, y_pred))
        fp = sum(gold != label and pred == label for gold, pred in zip(y_true, y_pred))
        fn = sum(gold == label and pred != label for gold, pred in zip(y_true, y_pred))
        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / (tp + fn) if (tp + fn) else 0.0
        f1_scores.append(_f1(precision, recall))
    return sum(f1_scores) / len(f1_scores)


def _f1(precision: float, recall: float) -> float:
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)

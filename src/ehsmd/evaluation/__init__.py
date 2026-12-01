"""Metric helpers for a later evaluation phase.

Functions in this package score labels the caller supplies. They do not load
a dataset, run a model, or record a project result.
"""

from ehsmd.evaluation.metrics import macro_f1

__all__ = ["macro_f1"]

"""Inference status for the API and the Streamlit demo.

Prediction returns an error until a validated checkpoint is registered.
This package does not invent a label or a confidence score.
"""

from ehsmd.inference.service import ModelUnavailable, predict

__all__ = ["ModelUnavailable", "predict"]

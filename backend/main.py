"""HTTP API for the detection engine.

The service starts without a model. ``POST /predict`` returns 503 until
annotation, validation, and training have produced a registered checkpoint.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from ehsmd.config import load_config
from ehsmd.inference.service import ModelUnavailable, predict

app = FastAPI(
    title="Ethiopian Misinformation and Toxic Speech Detection",
    version="0.1.0",
)


class PredictRequest(BaseModel):
    """Text submitted for one of the three classification tasks."""

    text: str = Field(min_length=1)
    task: str = Field(min_length=1)
    language: str | None = None


@app.get("/health")
def health() -> dict[str, object]:
    """Report that the API process is up and that no model is loaded."""
    config = load_config()
    return {
        "status": "ok",
        "phase": "scaffold",
        "models_loaded": False,
        "training_enabled": bool(config["training"]["enabled"]),
    }


@app.get("/tasks")
def tasks() -> dict[str, object]:
    """List the classification tasks and project languages from configuration."""
    config = load_config()
    return {
        "tasks": config["tasks"],
        "languages": config["project"]["languages"],
    }


@app.post("/predict")
def predict_endpoint(body: PredictRequest) -> dict[str, object]:
    """Refuse prediction until a validated model exists."""
    try:
        return predict(body.text, body.task, body.language)
    except ModelUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

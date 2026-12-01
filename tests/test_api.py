"""Tests for inference, explainability, and the HTTP API."""

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from ehsmd.explainability import ExplainabilityUnavailable, explain_prediction
from ehsmd.inference import ModelUnavailable, predict

client = TestClient(app)


def test_health_and_tasks() -> None:
    health = client.get("/health")
    assert health.status_code == 200
    body = health.json()
    assert body["status"] == "ok"
    assert body["models_loaded"] is False

    tasks = client.get("/tasks")
    assert tasks.status_code == 200
    assert tasks.json()["tasks"] == ["sentiment", "hate_speech", "misinformation"]


def test_predict_is_unavailable() -> None:
    with pytest.raises(ModelUnavailable):
        predict("ሰላም", "sentiment", "am")
    response = client.post(
        "/predict",
        json={"text": "ሰላም", "task": "sentiment", "language": "am"},
    )
    assert response.status_code == 503
    assert "No model is available" in response.json()["detail"]


def test_predict_rejects_an_empty_post() -> None:
    response = client.post("/predict", json={"text": "", "task": "sentiment"})
    assert response.status_code == 422


def test_explainability_is_unavailable() -> None:
    with pytest.raises(ExplainabilityUnavailable):
        explain_prediction("ሰላም", "hate_speech", None)
    with pytest.raises(ExplainabilityUnavailable):
        explain_prediction("ሰላም", "hate_speech", "models/checkpoint")

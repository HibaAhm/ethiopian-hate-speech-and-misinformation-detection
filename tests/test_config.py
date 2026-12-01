"""Tests for configuration and the dataset registry."""

from __future__ import annotations

import pytest

from ehsmd.config import load_config, load_dataset_registry, load_labels, project_root
from ehsmd.registry import validate_dataset_registry


def test_project_files_resolve() -> None:
    root = project_root()
    config = load_config()
    assert (root / "configs" / "config.yaml").is_file()
    assert config["project"]["group"] == "Group 03"
    assert config["tasks"] == ["sentiment", "hate_speech", "misinformation"]
    assert config["training"]["require_validation_report"] is True
    for relative in config["paths"].values():
        if str(relative).endswith(".yaml"):
            assert (root / relative).is_file()


def test_labels_cover_the_three_tasks() -> None:
    labels = load_labels()
    assert "am" in labels["languages"]
    assert "om" in labels["languages"]
    assert "mixed" in labels["languages"]
    assert {"negative", "neutral", "positive"} <= set(labels["sentiment"])
    assert {"none", "offensive", "hate"} <= set(labels["hate_speech"])
    assert "no_claim" in labels["misinformation"]


def test_empty_dataset_registry_is_valid() -> None:
    validate_dataset_registry(load_dataset_registry())


def test_registry_rejects_a_placeholder_checksum() -> None:
    registry = {
        "datasets": [
            {
                "id": "local-sample",
                "name": "Sample",
                "location": "data/raw/sample.jsonl",
                "license": "unknown",
                "languages": ["am"],
                "tasks": ["sentiment"],
                "sha256": "todo",
                "source_url": "https://example.test/source",
            }
        ]
    }
    with pytest.raises(ValueError, match="sha256"):
        validate_dataset_registry(registry)

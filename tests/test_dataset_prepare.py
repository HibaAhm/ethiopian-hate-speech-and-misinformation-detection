"""Tests for mapping public dataset files. No network and no real posts."""

import json
from pathlib import Path

import pytest

from ehsmd.datasets.acquire import prepare_catalog
from ehsmd.datasets.prepare import cohen_kappa, map_rows
from ehsmd.training import training_is_allowed


def test_mapper_keeps_one_task_and_drops_unknown_labels() -> None:
    mapped, stats = map_rows(
        [
            {"tweet": "Akkam", "label": "positive"},
            {"tweet": "   ", "label": "negative"},
            {"tweet": "ሰላም", "label": "mystery"},
        ],
        source_id="sample",
        split="train",
        language="om",
        task="sentiment",
        text_column="tweet",
        label_column="label",
        label_map={"positive": "positive", "negative": "negative", "neutral": "neutral"},
    )
    assert stats["kept"] == 1
    assert stats["missing_text"] == 1
    assert stats["unknown_label"] == 1
    assert mapped[0]["task"] == "sentiment"
    assert "hate_speech" not in mapped[0]
    assert mapped[0]["label"] == "positive"


def test_kappa_is_computed_from_the_pairs() -> None:
    assert cohen_kappa(["a", "a", "b"], ["a", "b", "b"]) == pytest.approx(0.4)


def test_prepare_uses_local_files_and_blocks_training(tmp_path: Path) -> None:
    raw = tmp_path / "fixture"
    raw.mkdir()
    train = raw / "train.tsv"
    test = raw / "test.tsv"
    train.write_text("tweet\tlabel\nAkkam\tpositive\nሰላም\tnegative\n", encoding="utf-8")
    test.write_text("tweet\tlabel\nAkkam\tneutral\nHello\tpositive\n", encoding="utf-8")
    catalog = [
        {
            "id": "sample-sent",
            "hub_id": "example/sample",
            "source_url": "https://example.test/sample",
            "license": "cc-by-nc-sa-2.0",
            "task": "sentiment",
            "language": "om",
            "text_column": "tweet",
            "label_column": "label",
            "label_map": {"positive": "positive", "negative": "negative", "neutral": "neutral"},
            "files": [
                {"split": "train", "filename": "train.tsv"},
                {"split": "test", "filename": "test.tsv"},
            ],
        }
    ]

    def downloader(hub_id: str, filename: str) -> bytes:
        assert hub_id == "example/sample"
        return (raw / filename).read_bytes()

    report = prepare_catalog(tmp_path, catalog=catalog, downloader=downloader)
    original = (tmp_path / "data" / "raw" / "huggingface" / "sample-sent" / "train.tsv").read_bytes()
    prepare_catalog(tmp_path, catalog=catalog, downloader=downloader)
    assert (tmp_path / "data" / "raw" / "huggingface" / "sample-sent" / "train.tsv").read_bytes() == original
    assert report["status"] == "audited"
    assert report["split_audit"]["exact_text_overlap"]["sample-sent"]["train_and_test"] == 1
    registry = (tmp_path / "configs" / "datasets.yaml").read_text(encoding="utf-8")
    assert "todo" not in registry
    processed = tmp_path / "data" / "processed" / "huggingface" / "sample-sent-train.jsonl"
    first = json.loads(processed.read_text(encoding="utf-8").splitlines()[0])
    assert first["label"] == "positive"
    assert training_is_allowed(tmp_path / "data" / "validation" / "report.json") is False


def test_annotator_kappa_is_computed_and_does_not_open_training(tmp_path: Path) -> None:
    raw = tmp_path / "fixture"
    raw.mkdir()
    (raw / "train.tsv").write_text("hate\tone\noffensive\ttwo\n", encoding="utf-8")
    (raw / "annotators.tsv").write_text(
        "1\ta\ta\tx\tone\n2\ta\tb\tx\ttwo\n3\tb\tb\tx\tthree\n",
        encoding="utf-8",
    )
    catalog = [
        {
            "id": "sample-hate",
            "hub_id": "example/hate",
            "source_url": "https://example.test/hate",
            "license": "not-stated-on-dataset-card",
            "task": "hate_speech",
            "language": "am",
            "text_column": "text",
            "label_column": "label",
            "columns": ["label", "text"],
            "label_map": {"hate": "hate", "offensive": "offensive", "normal": "none"},
            "files": [{"split": "train", "filename": "train.tsv"}],
            "annotator_columns": ["record_id", "annotator_a", "annotator_b", "gold", "text"],
            "annotator_files": [{"split": "train", "filename": "annotators.tsv"}],
        }
    ]

    def downloader(hub_id: str, filename: str) -> bytes:
        return (raw / filename).read_bytes()

    report = prepare_catalog(tmp_path, catalog=catalog, downloader=downloader)
    assert report["agreement"]["value"] == pytest.approx(0.4)
    assert report["agreement"]["minimum"] is None
    assert report["agreement"]["by_split"][0]["pairs"] == 3
    processed = (tmp_path / "data" / "processed" / "huggingface" / "sample-hate-train.jsonl").read_text(
        encoding="utf-8"
    )
    assert "record_id" not in processed
    assert training_is_allowed(tmp_path / "data" / "validation" / "report.json") is False

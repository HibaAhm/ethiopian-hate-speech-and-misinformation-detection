"""Tests for collection guards and raw-file protection."""

from pathlib import Path

import pytest

from ehsmd.collection import assert_telegram_ready, assert_web_source_allowed
from ehsmd.collection.telegram import TelegramConfigError
from ehsmd.collection.web import WebCollectionError
from ehsmd.storage import raw_output_path


def test_telegram_requires_credentials_and_an_allowlist() -> None:
    with pytest.raises(TelegramConfigError, match="credentials"):
        assert_telegram_ready([], {"TELEGRAM_API_ID": "", "TELEGRAM_API_HASH": ""})
    with pytest.raises(TelegramConfigError, match="allowlist"):
        assert_telegram_ready([], {"TELEGRAM_API_ID": "1", "TELEGRAM_API_HASH": "abc"})
    assert_telegram_ready(["public_channel"], {"TELEGRAM_API_ID": "1", "TELEGRAM_API_HASH": "abc"})


def test_web_collection_stays_inside_the_allowlist() -> None:
    with pytest.raises(WebCollectionError, match="allowlist"):
        assert_web_source_allowed("https://example.test/post", [])
    with pytest.raises(WebCollectionError):
        assert_web_source_allowed("ftp://example.test/post", ["example.test"])
    assert assert_web_source_allowed("https://example.test/post", ["example.test"]) == "example.test"


def test_raw_output_path_does_not_overwrite(tmp_path: Path) -> None:
    existing = tmp_path / "posts.jsonl"
    existing.write_text("original", encoding="utf-8")
    with pytest.raises(FileExistsError):
        raw_output_path(tmp_path, "posts.jsonl")
    assert existing.read_text(encoding="utf-8") == "original"
    assert raw_output_path(tmp_path, "new.jsonl") == tmp_path / "new.jsonl"

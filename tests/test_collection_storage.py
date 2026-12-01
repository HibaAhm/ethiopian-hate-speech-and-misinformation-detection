"""Tests for records, storage, retries, and collection settings."""

from datetime import datetime, timezone
from pathlib import Path

import pytest

from ehsmd.collection.records import (
    CollectedRecord,
    CollectionIntegrityError,
    make_record_id,
    reject_personal_fields,
)
from ehsmd.collection.retry import RateLimitStop, RetryPolicy, RetryableError, retry_call
from ehsmd.collection.settings import CollectionError, load_collection_settings
from ehsmd.collection.store import RawCollectionStore
from tests.collection_helpers import make_settings


def test_record_id_is_stable_and_personal_keys_are_refused() -> None:
    first = make_record_id("telegram", "newsroom", "15")
    assert first == make_record_id("telegram", "newsroom", "15")
    assert first != make_record_id("telegram", "newsroom", "16")
    with pytest.raises(ValueError, match="personal"):
        reject_personal_fields({"metadata": {"username": "someone"}})


def test_store_appends_without_rewriting_existing_lines(tmp_path: Path) -> None:
    store = RawCollectionStore(tmp_path, "NewsRoom")
    first = _record("1", "ሰላም")
    store.append([first])
    original = store.jsonl_path.read_bytes()
    store.append([first, _record("2", "Akkam")])
    combined = store.jsonl_path.read_bytes()
    assert combined.startswith(original)
    assert original in combined
    index = store.load_index()
    assert len(index.record_ids) == 2
    assert store.jsonl_path.read_text(encoding="utf-8").count(first.record_id) == 1
    csv_text = store.csv_path.read_text(encoding="utf-8")
    assert "ሰላም" in csv_text
    assert "username" not in csv_text


def test_corrupt_raw_file_is_not_rewritten(tmp_path: Path) -> None:
    store = RawCollectionStore(tmp_path, "newsroom")
    store.jsonl_path.write_text("{not-json}\n", encoding="utf-8")
    with pytest.raises(CollectionIntegrityError, match="not modified"):
        store.load_index()
    assert store.jsonl_path.read_text(encoding="utf-8") == "{not-json}\n"


def test_retry_uses_the_server_wait_and_stops_when_it_is_too_long() -> None:
    waits: list[float] = []
    calls = {"count": 0}

    def operation() -> str:
        calls["count"] += 1
        if calls["count"] == 1:
            raise RetryableError("flood", seconds=2)
        return "ok"

    policy = RetryPolicy(3, 1, 5, 30)
    assert retry_call(operation, policy=policy, sleep=waits.append) == "ok"
    assert waits == [2]

    def always_flood() -> None:
        error = RetryableError("flood", seconds=100)
        raise error

    with pytest.raises(RateLimitStop):
        retry_call(always_flood, policy=policy, sleep=waits.append)


def test_settings_reject_unapproved_or_private_targets(tmp_path: Path) -> None:
    with pytest.raises(CollectionError, match="allowlist"):
        make_settings(tmp_path, channels=["PublicNews"], telegram_allow=[])
    with pytest.raises(Exception, match="public channel"):
        make_settings(tmp_path, channels=["https://t.me/+private"], telegram_allow=["https://t.me/+private"])
    with pytest.raises(CollectionError, match="official_api"):
        make_settings(
            tmp_path,
            platforms=[
                {
                    "id": "example",
                    "enabled": True,
                    "platform": "example",
                    "access_mode": "scrape",
                    "source_name": "Example",
                    "permission_note": "not allowed",
                }
            ],
            social_allow=["example"],
        )


def test_repository_collection_config_loads() -> None:
    settings = load_collection_settings()
    assert settings.respect_robots_txt is True
    assert settings.page_size == 100


def _record(native_id: str, text: str) -> CollectedRecord:
    return CollectedRecord(
        record_id=make_record_id("telegram", "newsroom", native_id),
        source_type="telegram",
        source_name="Synthetic Channel",
        source_url=None,
        collected_at=datetime(2024, 6, 1, tzinfo=timezone.utc).isoformat(),
        published_at=None,
        language="am",
        title=None,
        text=text,
        content_role="message",
        parent_record_id=None,
        native_id=native_id,
        metadata={"text_sha256": "abc"},
    )

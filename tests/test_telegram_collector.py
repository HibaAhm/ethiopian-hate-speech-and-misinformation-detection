"""Telegram collector tests. Messages are synthetic and are not stored in Git."""

from datetime import datetime, timezone
from pathlib import Path

import pytest

from ehsmd.collection.records import CollectionError
from ehsmd.collection.telegram import TelegramPermissionError
from ehsmd.collection.telegram_collect import (
    ChannelDescription,
    TelegramMessage,
    collect_telegram,
)
from tests.collection_helpers import make_settings


class FakeTelegram:
    def __init__(self, messages: list[TelegramMessage], description: ChannelDescription | None = None) -> None:
        self.messages = messages
        self.description = description
        self.fetch_calls = 0

    def describe_channel(self, username: str) -> ChannelDescription:
        if self.description is not None:
            return self.description
        return ChannelDescription(
            username=username,
            title="Synthetic Channel",
            entity_type="channel",
            broadcast=True,
            megagroup=False,
        )

    def fetch_messages(self, username: str, *, page_size: int, min_id: int) -> list[TelegramMessage]:
        self.fetch_calls += 1
        eligible = [item for item in self.messages if item.message_id > min_id]
        return eligible[:page_size]


def test_dry_run_does_not_call_telegram_or_write_files(tmp_path: Path) -> None:
    settings = make_settings(
        tmp_path,
        channels=[{"username": "PublicNews", "language": "am"}],
        telegram_allow=["PublicNews"],
    )
    client = FakeTelegram([])
    stats = collect_telegram(settings, dry_run=True, client=None)
    assert stats.written == 0
    assert stats.sources == 1
    assert client.fetch_calls == 0
    assert not (tmp_path / "data" / "raw" / "telegram").exists()


def test_live_run_is_bounded_paginated_and_resumable(tmp_path: Path) -> None:
    settings = make_settings(
        tmp_path,
        channels=[{"username": "PublicNews", "language": "am"}],
        telegram_allow=["PublicNews"],
        start_date="2024-01-01",
        end_date="2024-01-31",
        page_size=2,
    )
    messages = [
        _message(1, "old", "2023-12-01"),
        _message(2, "ሰላም", "2024-01-10"),
        _message(3, "Akkam", "2024-01-11"),
        _message(4, "later", "2024-02-01"),
    ]
    client = FakeTelegram(messages)
    first = collect_telegram(
        settings,
        dry_run=False,
        client=client,
        max_pages=1,
        sleep=lambda _seconds: None,
        now=_clock,
    )
    assert first.written == 1
    assert first.skipped_out_of_range == 1
    store = tmp_path / "data" / "raw" / "telegram" / "publicnews.jsonl"
    after_first = store.read_text(encoding="utf-8")
    assert "ሰላም" in after_first
    assert "Akkam" not in after_first

    second = collect_telegram(
        settings,
        dry_run=False,
        client=client,
        max_pages=2,
        sleep=lambda _seconds: None,
        now=_clock,
    )
    assert second.written == 1
    assert second.duplicates == 0
    combined = store.read_text(encoding="utf-8")
    assert combined.startswith(after_first)
    assert "Akkam" in combined
    assert "later" not in combined
    assert "username" not in combined
    stats_files = list((tmp_path / "logs" / "collection").glob("*.json"))
    assert stats_files
    assert "ሰላም" not in stats_files[-1].read_text(encoding="utf-8")


def test_duplicate_message_is_not_stored_twice(tmp_path: Path) -> None:
    settings = make_settings(
        tmp_path,
        channels=["PublicNews"],
        telegram_allow=["publicnews"],
        start_date="2024-01-01",
        page_size=10,
    )
    client = FakeTelegram([_message(5, "Hello ሰላም", "2024-01-02"), _message(6, "Hello ሰላም", "2024-01-03")])
    stats = collect_telegram(
        settings,
        dry_run=False,
        client=client,
        sleep=lambda _seconds: None,
        now=_clock,
    )
    assert stats.written == 2
    assert stats.identical_text == 1
    state = tmp_path / "data" / "raw" / "telegram" / "_state" / "publicnews.json"
    state.unlink()
    again = collect_telegram(
        settings,
        dry_run=False,
        client=client,
        sleep=lambda _seconds: None,
        now=_clock,
    )
    assert again.written == 0
    assert again.duplicates == 2


def test_groups_are_refused_before_messages_are_read(tmp_path: Path) -> None:
    settings = make_settings(
        tmp_path,
        channels=["PublicNews"],
        telegram_allow=["PublicNews"],
        start_date="2024-01-01",
    )
    client = FakeTelegram(
        [_message(1, "ሰላም", "2024-01-02")],
        description=ChannelDescription(
            username="PublicNews",
            title="A group",
            entity_type="channel",
            broadcast=False,
            megagroup=True,
        ),
    )
    with pytest.raises(TelegramPermissionError, match="group"):
        collect_telegram(settings, dry_run=False, client=client, sleep=lambda _seconds: None, now=_clock)
    assert client.fetch_calls == 0


def test_live_run_without_a_bound_is_refused(tmp_path: Path) -> None:
    settings = make_settings(tmp_path, channels=["PublicNews"], telegram_allow=["PublicNews"])
    with pytest.raises(CollectionError, match="max_pages"):
        collect_telegram(settings, dry_run=False, client=FakeTelegram([]), sleep=lambda _seconds: None)


def _message(message_id: int, text: str, day: str) -> TelegramMessage:
    return TelegramMessage(
        message_id=message_id,
        text=text,
        published_at=datetime.fromisoformat(day).replace(tzinfo=timezone.utc),
        views=3,
        has_media=False,
    )


def _clock() -> datetime:
    return datetime(2024, 6, 1, tzinfo=timezone.utc)

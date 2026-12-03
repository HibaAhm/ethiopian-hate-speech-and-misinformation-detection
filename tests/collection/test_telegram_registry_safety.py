"""Extra registry-collector checks. Synthetic messages only. No network."""

from __future__ import annotations

import json
from datetime import datetime, timezone

import pytest
from telethon.errors import ChannelPrivateError, FloodWaitError

from collection.telegram.telegram_collector import (
    ChannelFacts,
    PublicMessage,
    TelegramCollectorError,
    TelethonPublicReader,
    collect_approved_channels,
)
from ehsmd.collection.retry import RetryPolicy
from ehsmd.collection.telegram import TelegramPermissionError


class FakeReader:
    def __init__(self, facts: ChannelFacts, messages: list[PublicMessage]) -> None:
        self.facts = facts
        self.messages = messages
        self.described = 0

    def describe_channel(self, username: str) -> ChannelFacts:
        self.described += 1
        return self.facts

    def iter_messages(self, username: str):
        return list(self.messages)

    def close(self) -> None:
        return None


def _write_registry(root, rows: list[str]) -> None:
    path = root / "data" / "source_registry" / "telegram_sources.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    header = "channel_username,language,approval_status,notes\n"
    path.write_text(header + "".join(row if row.endswith("\n") else row + "\n" for row in rows), encoding="utf-8")


def _facts(username: str = "PublicChannel") -> ChannelFacts:
    return ChannelFacts(
        username=username,
        title="Public Channel",
        entity_type="channel",
        broadcast=True,
        megagroup=False,
    )


def _message(message_id: int, text: str) -> PublicMessage:
    return PublicMessage(
        message_id=message_id,
        text=text,
        message_date=datetime(2024, 6, 1, tzinfo=timezone.utc),
    )


def test_approved_status_ignores_case_and_whitespace(tmp_path) -> None:
    _write_registry(tmp_path, ["PublicChannel,am, Approved ,public"])
    counts = collect_approved_channels(
        tmp_path, reader=FakeReader(_facts(), [_message(1, "post")]), max_messages=20
    )
    assert counts["written"] == 1


def test_malformed_registry_rows_are_refused(tmp_path) -> None:
    path = tmp_path / "data" / "source_registry" / "telegram_sources.csv"
    path.parent.mkdir(parents=True)
    path.write_text("channel_username,language\nPublicChannel,am\n", encoding="utf-8")
    with pytest.raises(TelegramCollectorError, match="columns"):
        collect_approved_channels(tmp_path, reader=FakeReader(_facts(), []))

    _write_registry(tmp_path, ["PublicChannel,xx,approved,bad language"])
    with pytest.raises(TelegramCollectorError, match="language"):
        collect_approved_channels(tmp_path, reader=FakeReader(_facts(), []))

    _write_registry(tmp_path, ["https://t.me/joinchat/abc,am,approved,invite"])
    with pytest.raises(TelegramPermissionError, match="public channel"):
        collect_approved_channels(tmp_path, reader=FakeReader(_facts(), []))


def test_resume_stops_at_20_and_skips_stored_ids(tmp_path) -> None:
    _write_registry(tmp_path, ["PublicChannel,am,approved,public"])
    destination = tmp_path / "data" / "raw" / "telegram" / "publicchannel.jsonl"
    destination.parent.mkdir(parents=True)
    existing = []
    for message_id in range(1, 6):
        existing.append(
            json.dumps(
                {
                    "message_id": message_id,
                    "channel_name": "Public Channel",
                    "channel_username": "PublicChannel",
                    "text": f"stored {message_id}",
                    "message_date": "2024-06-01T00:00:00+00:00",
                    "message_url": f"https://t.me/PublicChannel/{message_id}",
                    "collection_date": "2024-06-02T00:00:00+00:00",
                    "language": "am",
                }
            )
        )
    destination.write_text("\n".join(existing) + "\n", encoding="utf-8")
    messages = [_message(message_id, f"post {message_id}") for message_id in range(1, 26)]
    counts = collect_approved_channels(tmp_path, reader=FakeReader(_facts(), messages), max_messages=20)
    assert counts["written"] == 15
    assert counts["duplicates"] == 5
    rows = [json.loads(line) for line in destination.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 20
    assert [row["message_id"] for row in rows[:5]] == [1, 2, 3, 4, 5]


def test_duplicate_ids_in_one_scan_are_stored_once(tmp_path) -> None:
    _write_registry(tmp_path, ["PublicChannel,om,approved,public"])
    messages = [_message(4, "first"), _message(4, "repeat"), _message(5, "next")]
    counts = collect_approved_channels(tmp_path, reader=FakeReader(_facts(), messages))
    assert counts["written"] == 2
    assert counts["duplicates"] == 1


def test_damaged_jsonl_is_not_rewritten(tmp_path) -> None:
    _write_registry(tmp_path, ["PublicChannel,am,approved,public"])
    destination = tmp_path / "data" / "raw" / "telegram" / "publicchannel.jsonl"
    destination.parent.mkdir(parents=True)
    destination.write_text("{not json}\n", encoding="utf-8")
    before = destination.read_bytes()
    with pytest.raises(TelegramCollectorError, match="damaged"):
        collect_approved_channels(tmp_path, reader=FakeReader(_facts(), [_message(1, "new")]))
    assert destination.read_bytes() == before


def test_private_channel_error_stores_nothing(tmp_path) -> None:
    class Channel:
        username = "PublicChannel"
        title = "Public Channel"
        broadcast = True
        megagroup = False

    class Client:
        def __init__(self) -> None:
            self.calls = 0

        def get_entity(self, username: str):
            self.calls += 1
            raise ChannelPrivateError(None)

        def disconnect(self) -> None:
            return None

    _write_registry(tmp_path, ["PublicChannel,am,approved,public"])
    client = Client()
    reader = TelethonPublicReader(
        client,
        policy=RetryPolicy(2, 0, 1, 30),
        sleep=lambda _seconds: None,
    )
    with pytest.raises(TelegramPermissionError, match="private"):
        collect_approved_channels(tmp_path, reader=reader)
    assert client.calls == 1
    assert not (tmp_path / "data" / "raw" / "telegram" / "publicchannel.jsonl").exists()


def test_flood_wait_is_retried_then_read(tmp_path) -> None:
    class Channel:
        username = "PublicChannel"
        title = "Public Channel"
        broadcast = True
        megagroup = False

    class Client:
        def __init__(self) -> None:
            self.calls = 0

        def get_entity(self, username: str):
            self.calls += 1
            if self.calls == 1:
                raise FloodWaitError(None, capture=1)
            return Channel()

        def get_messages(self, entity, limit: int):
            return []

        def disconnect(self) -> None:
            return None

    waits: list[float] = []
    _write_registry(tmp_path, ["PublicChannel,am,approved,public"])
    reader = TelethonPublicReader(
        Client(),
        policy=RetryPolicy(4, 1, 60, 900),
        sleep=waits.append,
    )
    counts = collect_approved_channels(tmp_path, reader=reader, max_messages=20)
    assert counts["written"] == 0
    assert waits == [1]

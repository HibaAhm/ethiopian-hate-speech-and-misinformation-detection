"""Registry Telegram collector. Synthetic messages only. No network."""

from __future__ import annotations

import json
from datetime import datetime, timezone

import pytest

from collection.telegram.telegram_collector import (
    ChannelFacts,
    PublicMessage,
    TelegramCollectorError,
    _public_error,
    collect_approved_channels,
)
from ehsmd.collection.telegram import TelegramPermissionError


class FakeReader:
    def __init__(self, facts: ChannelFacts, messages: list[PublicMessage]) -> None:
        self.facts = facts
        self.messages = messages
        self.closed = False
        self.described = 0

    def describe_channel(self, username: str) -> ChannelFacts:
        self.described += 1
        return self.facts

    def iter_messages(self, username: str):
        return list(self.messages)

    def close(self) -> None:
        self.closed = True


def _write_registry(root, rows: list[tuple[str, str, str, str]]) -> None:
    path = root / "data" / "source_registry" / "telegram_sources.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["channel_username,language,approval_status,notes"]
    lines.extend(",".join(row) for row in rows)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _facts(username: str = "PublicChannel", *, megagroup: bool = False) -> ChannelFacts:
    return ChannelFacts(
        username=username,
        title="Public Channel",
        entity_type="channel",
        broadcast=not megagroup,
        megagroup=megagroup,
    )


def _message(message_id: int, text: str, day: int = 1) -> PublicMessage:
    return PublicMessage(
        message_id=message_id,
        text=text,
        message_date=datetime(2024, 1, day, tzinfo=timezone.utc),
    )


def test_empty_approval_does_not_read_messages(tmp_path) -> None:
    _write_registry(tmp_path, [("PublicChannel", "am", "pending", "waiting")])
    reader = FakeReader(_facts(), [_message(1, "should not be stored")])
    with pytest.raises(TelegramCollectorError, match="No approved"):
        collect_approved_channels(tmp_path, reader=reader)
    assert reader.described == 0
    assert not (tmp_path / "data" / "raw" / "telegram" / "publicchannel.jsonl").exists()


def test_collects_at_most_20_and_skips_duplicates(tmp_path) -> None:
    _write_registry(tmp_path, [("PublicChannel", "am", "approved", "public broadcast")])
    messages = [_message(index, f"post {index}", day=1) for index in range(1, 25)]
    reader = FakeReader(_facts(), messages)
    first = collect_approved_channels(tmp_path, reader=reader, max_messages=20)
    assert first["written"] == 20
    second = collect_approved_channels(tmp_path, reader=reader, max_messages=20)
    assert second["written"] == 0
    assert second["duplicates"] == 0
    path = tmp_path / "data" / "raw" / "telegram" / "publicchannel.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 20
    assert rows[0]["message_id"] == 1
    assert rows[0]["message_url"] == "https://t.me/PublicChannel/1"
    assert rows[0]["channel_name"] == "Public Channel"
    assert "username" not in rows[0]["text"]
    assert not (tmp_path / "data" / "raw" / "huggingface").exists()


def test_date_filter_and_private_group(tmp_path) -> None:
    _write_registry(tmp_path, [("PublicChannel", "om", "approved", "")])
    messages = [_message(1, "early", day=1), _message(2, "inside", day=10), _message(3, "late", day=20)]
    reader = FakeReader(_facts(), list(reversed(messages)))
    counts = collect_approved_channels(
        tmp_path,
        reader=reader,
        start_date=datetime(2024, 1, 5, tzinfo=timezone.utc),
        end_date=datetime(2024, 1, 15, tzinfo=timezone.utc),
    )
    assert counts["written"] == 1
    stored = json.loads((tmp_path / "data" / "raw" / "telegram" / "publicchannel.jsonl").read_text(encoding="utf-8"))
    assert stored["text"] == "inside"

    group = FakeReader(_facts(megagroup=True), [_message(9, "group post")])
    with pytest.raises(TelegramPermissionError):
        collect_approved_channels(tmp_path, reader=group)
    assert "group post" not in (tmp_path / "data" / "raw" / "telegram" / "publicchannel.jsonl").read_text(
        encoding="utf-8"
    )


def test_channel_argument_collects_only_the_selected_approved_row(tmp_path) -> None:
    _write_registry(
        tmp_path,
        [
            ("fanatelevision", "am", "approved", "already collected"),
            ("afanoromofana", "om", "approved", "oromo"),
        ],
    )
    reader = FakeReader(_facts("afanoromofana"), [_message(7, "Oromo post")])

    def describe(username: str) -> ChannelFacts:
        reader.described += 1
        reader.seen.append(username)
        return _facts(username)

    reader.describe_channel = describe  # type: ignore[method-assign]
    reader.seen = []
    counts = collect_approved_channels(tmp_path, reader=reader, channel="afanoromofana", max_messages=20)
    assert counts["written"] == 1
    assert reader.seen == ["afanoromofana"]
    assert (tmp_path / "data" / "raw" / "telegram" / "afanoromofana.jsonl").is_file()
    assert not (tmp_path / "data" / "raw" / "telegram" / "fanatelevision.jsonl").exists()


def test_pending_or_missing_channel_does_not_contact_the_reader(tmp_path) -> None:
    _write_registry(tmp_path, [("afanoromofana", "om", "pending", "oromo")])
    reader = FakeReader(_facts("afanoromofana"), [_message(1, "do not store")])
    with pytest.raises(TelegramCollectorError, match="not approved"):
        collect_approved_channels(tmp_path, reader=reader, channel="afanoromofana")
    with pytest.raises(TelegramCollectorError, match="not in"):
        collect_approved_channels(tmp_path, reader=reader, channel="missingchannel")
    assert reader.described == 0
    assert not (tmp_path / "data" / "raw" / "telegram").exists()


def test_dry_run_reports_the_channel_and_writes_nothing(tmp_path) -> None:
    _write_registry(
        tmp_path,
        [
            ("fanatelevision", "am", "approved", ""),
            ("afanoromofana", "om", "approved", ""),
        ],
    )
    reader = FakeReader(_facts(), [_message(1, "do not store")])
    plan = collect_approved_channels(tmp_path, reader=reader, channel="afanoromofana", dry_run=True)
    assert plan["dry_run"] is True
    assert plan["channels"] == ["afanoromofana"]
    assert plan["max_messages"] == 20
    assert plan["written"] == 0
    assert plan["output_files"] == ["data/raw/telegram/afanoromofana.jsonl"]
    assert reader.described == 0
    assert not (tmp_path / "data" / "raw" / "telegram").exists()

    all_approved = collect_approved_channels(tmp_path, reader=reader, dry_run=True)
    assert all_approved["channels"] == ["fanatelevision", "afanoromofana"]
    assert reader.described == 0


def test_test_mode_refuses_more_than_20_and_redacts_secrets(tmp_path, monkeypatch) -> None:
    _write_registry(tmp_path, [("PublicChannel", "am", "approved", "")])
    with pytest.raises(TelegramCollectorError, match="at most 20"):
        collect_approved_channels(tmp_path, reader=FakeReader(_facts(), []), max_messages=21)
    monkeypatch.setenv("TELEGRAM_API_HASH", "super-secret-hash")
    assert "[redacted]" in _public_error("failed with super-secret-hash")
    assert "super-secret-hash" not in _public_error("failed with super-secret-hash")

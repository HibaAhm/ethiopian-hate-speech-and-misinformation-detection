"""Telegram collection over an injected or Telethon-backed channel source.

The collector stores public channel posts. It does not read members, private
chats, or groups. Original message text is stored unchanged.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone

from ehsmd import __version__
from ehsmd.collection.records import (
    CollectedRecord,
    isoformat,
    make_record_id,
    text_fingerprint,
    utc_now,
)
from ehsmd.collection.settings import (
    CollectionSettings,
    TelegramChannel,
    assert_live_bound,
)
from ehsmd.collection.stats import CollectionStats, write_stats
from ehsmd.collection.store import RawCollectionStore
from ehsmd.collection.telegram import (
    TelegramConfigError,
    assert_public_broadcast,
    assert_telegram_ready,
)
from ehsmd.preprocessing import detect_script


@dataclass(frozen=True)
class ChannelDescription:
    """Public facts about a channel, with no member list."""

    username: str
    title: str
    entity_type: str
    broadcast: bool
    megagroup: bool


@dataclass(frozen=True)
class TelegramMessage:
    """One public channel message."""

    message_id: int
    text: str
    published_at: datetime
    views: int | None
    has_media: bool


class ChannelSource:
    """Page source implemented by Telethon or by a test double."""

    def describe_channel(self, username: str) -> ChannelDescription:
        raise NotImplementedError

    def fetch_messages(self, username: str, *, page_size: int, min_id: int) -> list[TelegramMessage]:
        raise NotImplementedError


def collect_telegram(
    settings: CollectionSettings,
    *,
    dry_run: bool,
    client: ChannelSource | None = None,
    max_pages: int | None = None,
    sleep: Callable[[float], None] | None = None,
    now: Callable[[], datetime] | None = None,
    logger: logging.Logger | None = None,
    environ: dict[str, str] | None = None,
) -> CollectionStats:
    """Collect configured public channels.

    A dry run with no client validates the configuration and does not open a
    network connection or write raw files. A live run requires credentials
    unless a client is injected, which is how the tests supply synthetic posts.
    """
    import time

    logger = logger or logging.getLogger("ehsmd.collection.telegram")
    sleep = sleep or time.sleep
    now = now or utc_now
    stats = CollectionStats(source_type="telegram", dry_run=dry_run)
    channels = settings.telegram_channels
    if not channels:
        raise TelegramConfigError(
            "No Telegram channels are configured. Add a public username to "
            "configs/collection.yaml and to collection.telegram_allowlist after permission review."
        )

    page_cap = settings.telegram_max_pages if max_pages is None else max_pages
    if dry_run and client is None:
        stats.sources = len(channels)
        stats.note = "Dry run only. Telegram was not contacted and no raw file was written."
        write_stats(stats, settings.log_dir, "telegram-dry-run")
        return stats

    owns_client = False
    try:
        if not dry_run:
            assert_live_bound(page_cap, settings.telegram_start, "Telegram")
            if client is None:
                assert_telegram_ready([channel.username for channel in channels], environ)
                from ehsmd.collection.telethon_client import TelethonChannelSource

                client = TelethonChannelSource.from_environment(settings, environ)
                owns_client = True
        assert client is not None
        for channel in channels:
            _collect_channel(
                settings,
                channel,
                client=client,
                stats=stats,
                dry_run=dry_run,
                page_cap=page_cap,
                sleep=sleep,
                now=now,
                logger=logger,
            )
        stats.sources = len(channels)
        if dry_run:
            stats.note = "Dry run fetched through the injected client and wrote no raw file."
        write_stats(stats, settings.log_dir, "telegram")
        return stats
    finally:
        if owns_client:
            client.close()


def _collect_channel(
    settings: CollectionSettings,
    channel: TelegramChannel,
    *,
    client: ChannelSource,
    stats: CollectionStats,
    dry_run: bool,
    page_cap: int | None,
    sleep: Callable[[float], None],
    now: Callable[[], datetime],
    logger: logging.Logger,
) -> None:
    description = client.describe_channel(channel.username)
    public_username = assert_public_broadcast(
        entity_type=description.entity_type,
        username=description.username,
        broadcast=description.broadcast,
        megagroup=description.megagroup,
    )
    if public_username.lower() != channel.username.lower():
        raise TelegramConfigError(
            f"Telegram returned @{public_username}, which does not match the configured @{channel.username}."
        )

    store = RawCollectionStore(settings.raw_root / "telegram", public_username)
    index = store.load_index() if not dry_run else store.load_index()
    state = store.load_state() if store.state_path.is_file() else {}
    min_id = int(state.get("last_message_id") or 0)
    pages = 0
    while page_cap is None or pages < page_cap:
        batch = client.fetch_messages(public_username, page_size=settings.page_size, min_id=min_id)
        if not batch:
            break
        pages += 1
        stats.pages += 1
        pending: list[CollectedRecord] = []
        stop = False
        for item in batch:
            if item.message_id <= min_id:
                continue
            stats.fetched += 1
            published = _as_utc(item.published_at)
            window = _window(published, settings.telegram_start, settings.telegram_end)
            if window == "after":
                stats.skipped_out_of_range += 1
                stop = True
                break
            min_id = item.message_id
            if window == "before":
                stats.skipped_out_of_range += 1
                continue
            if not item.text.strip():
                stats.skipped_empty += 1
                continue
            record = _record(channel, description, item, published, now())
            if record.record_id in index.record_ids:
                stats.duplicates += 1
                continue
            fingerprint = record.metadata["text_sha256"]
            if fingerprint in index.text_fingerprints:
                stats.identical_text += 1
            index.record_ids.add(record.record_id)
            index.text_fingerprints.add(fingerprint)
            pending.append(record)
        if pending and dry_run:
            stats.would_write += len(pending)
        elif pending:
            written = store.append(pending)
            stats.written += written
            stats.output_files = [str(store.jsonl_path), str(store.csv_path)]
            logger.info(
                "Appended %s record(s) for @%s. Last message id %s.",
                written,
                public_username,
                min_id,
            )
        if not dry_run:
            store.save_state(
                {
                    "source_type": "telegram",
                    "source_key": public_username,
                    "allowlist_entry": public_username,
                    "last_message_id": min_id,
                    "tool_version": __version__,
                    "updated_at": isoformat(now()),
                }
            )
        if stop or len(batch) < settings.page_size:
            break
        if settings.request_delay_seconds > 0:
            sleep(settings.request_delay_seconds)
    if pages == 0:
        logger.info("No messages returned for @%s.", public_username)


def _record(
    channel: TelegramChannel,
    description: ChannelDescription,
    item: TelegramMessage,
    published: datetime,
    collected_at: datetime,
) -> CollectedRecord:
    native_id = str(item.message_id)
    fingerprint = text_fingerprint(item.text)
    return CollectedRecord(
        record_id=make_record_id("telegram", channel.username.lower(), native_id),
        source_type="telegram",
        source_name=description.title or channel.username,
        source_url=f"https://t.me/{channel.username}/{item.message_id}",
        collected_at=isoformat(collected_at) or "",
        published_at=isoformat(published),
        language=channel.language,
        title=None,
        text=item.text,
        content_role="message",
        parent_record_id=None,
        native_id=native_id,
        metadata={
            "channel_name": description.title,
            "channel_handle": channel.username,
            "views": item.views,
            "has_media": item.has_media,
            "script": detect_script(item.text).label,
            "text_sha256": fingerprint,
        },
    )


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _window(published: datetime, start: datetime | None, end: datetime | None) -> str:
    if start is not None and published < start:
        return "before"
    if end is not None and published > end:
        return "after"
    return "inside"


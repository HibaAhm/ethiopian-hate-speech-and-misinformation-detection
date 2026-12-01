"""Official-API adapter boundary for public social-media comments.

No platform scraper is included. A live run calls only a client registered
with ``register_social_client``. The client must use that platform's official
API and must return comment text without account identifiers.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from ehsmd import __version__
from ehsmd.collection.records import (
    CollectedRecord,
    isoformat,
    make_record_id,
    text_fingerprint,
    utc_now,
)
from ehsmd.collection.settings import CollectionSettings, SocialPlatformConfig, assert_live_bound
from ehsmd.collection.stats import CollectionStats, write_stats
from ehsmd.collection.store import RawCollectionStore
from ehsmd.preprocessing import detect_script

SOCIAL_CLIENTS: dict[str, Callable[[SocialPlatformConfig], "SocialClient"]] = {}


class SocialPermissionError(RuntimeError):
    """Raised when a platform is not approved for official-API collection."""


@dataclass(frozen=True)
class SocialComment:
    """Public comment text returned by an official API client.

    There is no author field. Clients must drop usernames and user ids before
    constructing this object.
    """

    native_id: str
    text: str
    published_at: datetime | None
    source_url: str | None
    parent_native_id: str | None = None


@dataclass(frozen=True)
class SocialPage:
    """One page of comments and the cursor for the next page."""

    comments: list[SocialComment]
    next_cursor: str | None


class SocialClient:
    """Page client for one platform's official API."""

    def fetch_page(self, *, cursor: str | None, page_size: int) -> SocialPage:
        raise NotImplementedError


def register_social_client(
    platform_id: str,
    factory: Callable[[SocialPlatformConfig], SocialClient],
) -> None:
    """Register an official API factory. Tests unregister in a finally block."""
    if not platform_id.strip():
        raise ValueError("platform_id must be non-empty")
    SOCIAL_CLIENTS[platform_id] = factory


def collect_social(
    settings: CollectionSettings,
    *,
    dry_run: bool,
    clients: dict[str, SocialClient] | None = None,
    max_pages: int | None = None,
    sleep: Callable[[float], None] | None = None,
    now: Callable[[], datetime] | None = None,
    logger: logging.Logger | None = None,
) -> CollectionStats:
    """Collect public comments for enabled platforms.

    Dry run without ``clients`` does not call a registered factory. Live
    collection refuses a platform that has no official API client.
    """
    import time

    logger = logger or logging.getLogger("ehsmd.collection.social")
    sleep = sleep or time.sleep
    now = now or utc_now
    enabled = [platform for platform in settings.social_platforms if platform.enabled]
    if not enabled:
        raise SocialPermissionError(
            "No enabled social platforms. An official API client and an allowlist entry "
            "are both required. See docs/data_sources.md."
        )
    for platform in enabled:
        _assert_official(platform, settings)

    stats = CollectionStats(source_type="social_media", dry_run=dry_run, sources=len(enabled))
    page_cap = settings.social_max_pages if max_pages is None else max_pages
    if not dry_run:
        assert_live_bound(page_cap, None, "social")
    if dry_run and clients is None:
        stats.note = (
            "Dry run only. No official API was called and no raw file was written. "
            "A live run still needs a registered official API client."
        )
        write_stats(stats, settings.log_dir, "social-dry-run")
        return stats

    for platform in enabled:
        client = _resolve_client(platform, clients, dry_run)
        _collect_platform(
            settings,
            platform,
            client=client,
            stats=stats,
            dry_run=dry_run,
            page_cap=page_cap,
            sleep=sleep,
            now=now,
            logger=logger,
        )
    if dry_run:
        stats.note = "Dry run used the injected official-API client and wrote no raw file."
    write_stats(stats, settings.log_dir, "social")
    return stats


def _assert_official(platform: SocialPlatformConfig, settings: CollectionSettings) -> None:
    if platform.access_mode != "official_api":
        raise SocialPermissionError(
            f"{platform.platform} uses access mode {platform.access_mode!r}. "
            "Only official_api is allowed. This project does not bypass access controls."
        )
    allowed = {item.lower() for item in settings.social_allowlist}
    if platform.id.lower() not in allowed and platform.platform not in allowed:
        raise SocialPermissionError(f"{platform.id} is not on collection.social_platform_allowlist.")


def _resolve_client(
    platform: SocialPlatformConfig,
    clients: dict[str, SocialClient] | None,
    dry_run: bool,
) -> SocialClient:
    if clients is not None and platform.id in clients:
        return clients[platform.id]
    if dry_run:
        raise SocialPermissionError(
            f"Dry run for {platform.platform} was given no injected client. "
            "Refusing to call a registered live client during dry run."
        )
    factory = SOCIAL_CLIENTS.get(platform.id)
    if factory is None:
        raise SocialPermissionError(
            f"No official API client is registered for {platform.platform}. "
            "Register one that uses the platform's official API. Do not add a scraper."
        )
    return factory(platform)


def _collect_platform(
    settings: CollectionSettings,
    platform: SocialPlatformConfig,
    *,
    client: SocialClient,
    stats: CollectionStats,
    dry_run: bool,
    page_cap: int | None,
    sleep: Callable[[float], None],
    now: Callable[[], datetime],
    logger: logging.Logger,
) -> None:
    store = RawCollectionStore(settings.raw_root / "social_media", platform.id)
    index = store.load_index()
    state = store.load_state() if store.state_path.is_file() else {}
    cursor = state.get("cursor")
    if cursor is not None and not isinstance(cursor, str):
        cursor = None
    pages = 0
    while page_cap is None or pages < page_cap:
        page = client.fetch_page(cursor=cursor if isinstance(cursor, str) else None, page_size=settings.page_size)
        pages += 1
        stats.pages += 1
        if not page.comments and not page.next_cursor:
            break
        pending: list[CollectedRecord] = []
        for comment in page.comments:
            stats.fetched += 1
            if not comment.text.strip():
                stats.skipped_empty += 1
                continue
            record = _record(platform, comment, now())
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
            stats.written += store.append(pending)
            stats.output_files = [str(store.jsonl_path), str(store.csv_path)]
            logger.info("Appended %s comment(s) for %s.", len(pending), platform.id)
        cursor = page.next_cursor
        if not dry_run:
            store.save_state(
                {
                    "source_type": "social_media",
                    "source_key": platform.id,
                    "allowlist_entry": platform.platform,
                    "cursor": cursor,
                    "tool_version": __version__,
                    "updated_at": isoformat(now()),
                }
            )
        if not cursor:
            break
        if settings.request_delay_seconds > 0:
            sleep(settings.request_delay_seconds)


def _record(platform: SocialPlatformConfig, comment: SocialComment, collected_at: datetime) -> CollectedRecord:
    fingerprint = text_fingerprint(comment.text)
    parent = None
    if comment.parent_native_id:
        parent = make_record_id("social_media", platform.id, comment.parent_native_id)
    return CollectedRecord(
        record_id=make_record_id("social_media", platform.id, comment.native_id),
        source_type="social_media",
        source_name=platform.source_name,
        source_url=comment.source_url or platform.source_url,
        collected_at=isoformat(collected_at) or "",
        published_at=isoformat(comment.published_at),
        language=platform.language,
        title=None,
        text=comment.text,
        content_role="comment",
        parent_record_id=parent,
        native_id=comment.native_id,
        metadata={
            "platform": platform.platform,
            "access_mode": "official_api",
            "permission_note": platform.permission_note,
            "script": detect_script(comment.text).label,
            "text_sha256": fingerprint,
        },
    )

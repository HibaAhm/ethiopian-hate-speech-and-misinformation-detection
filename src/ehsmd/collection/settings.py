"""Load collection settings and check them against the permission allowlists."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from ehsmd.collection.records import CollectionError
from ehsmd.collection.retry import RetryPolicy
from ehsmd.collection.telegram import validate_public_channel_username
from ehsmd.config import load_config, load_yaml, project_root

ALLOWED_LANGUAGES = {"am", "om", "en", "mixed", "unknown"}


@dataclass(frozen=True)
class TelegramChannel:
    """One public channel the group has decided to read."""

    username: str
    language: str | None


@dataclass(frozen=True)
class NewsAdapterConfig:
    """CSS selectors for one permitted news site."""

    id: str
    enabled: bool
    source_name: str
    domains: tuple[str, ...]
    language: str | None
    permission_note: str
    listing_urls: tuple[str, ...]
    link_selector: str
    title_selector: str
    body_selector: str
    date_selector: str | None
    date_attribute: str | None
    comments_permitted: bool
    comment_selector: str | None
    comment_author_selector: str | None
    next_page_selector: str | None


@dataclass(frozen=True)
class SocialPlatformConfig:
    """A platform that may be read through its official API."""

    id: str
    enabled: bool
    platform: str
    access_mode: str
    source_name: str
    language: str | None
    permission_note: str
    source_url: str | None


@dataclass(frozen=True)
class CollectionSettings:
    """Resolved settings for all three collectors."""

    telegram_channels: tuple[TelegramChannel, ...]
    telegram_allowlist: tuple[str, ...]
    telegram_start: datetime | None
    telegram_end: datetime | None
    news_adapters: tuple[NewsAdapterConfig, ...]
    web_allowlist: tuple[str, ...]
    social_platforms: tuple[SocialPlatformConfig, ...]
    social_allowlist: tuple[str, ...]
    page_size: int
    telegram_max_pages: int | None
    news_max_pages: int | None
    social_max_pages: int | None
    respect_robots_txt: bool
    request_delay_seconds: float
    max_response_bytes: int
    user_agent: str
    retry: RetryPolicy
    raw_root: Path
    log_dir: Path
    session_dir: Path


def load_collection_settings(root: Path | None = None) -> CollectionSettings:
    """Load ``configs/config.yaml`` and ``configs/collection.yaml``."""
    root = root or project_root()
    project = load_config(root / "configs" / "config.yaml")
    collection_path = root / project["paths"]["collection_config"]
    return parse_collection_settings(project, load_yaml(collection_path), root)


def parse_collection_settings(
    project: dict[str, Any],
    collection: dict[str, Any],
    root: Path,
) -> CollectionSettings:
    """Validate the two configuration mappings."""
    permission = project["collection"]
    if permission.get("respect_robots_txt") is not True:
        raise CollectionError("robots.txt checks cannot be disabled for collection.")
    if permission.get("overwrite_raw_data") is not False:
        raise CollectionError("overwrite_raw_data must stay false.")

    runtime = collection.get("runtime") or {}
    retry_raw = runtime.get("retry") or {}
    telegram_raw = collection.get("telegram") or {}
    page_size = int(telegram_raw.get("page_size", 100))
    if page_size < 1 or page_size > 100:
        raise CollectionError("telegram.page_size must be from 1 to 100.")

    telegram_allow = tuple(_clean_list(permission.get("telegram_allowlist")))
    web_allow = tuple(item.lower() for item in _clean_list(permission.get("web_domain_allowlist")))
    social_allow = tuple(item.lower() for item in _clean_list(permission.get("social_platform_allowlist")))

    channels = tuple(_parse_channels(telegram_raw.get("channels") or [], telegram_allow))
    news_raw = collection.get("news") or {}
    social_raw = collection.get("social_media") or {}
    adapters = tuple(_parse_news(news_raw.get("adapters") or [], web_allow))
    platforms = tuple(_parse_social(social_raw.get("platforms") or [], social_allow))

    log_dir = root / str(runtime.get("log_dir", "logs/collection"))
    return CollectionSettings(
        telegram_channels=channels,
        telegram_allowlist=telegram_allow,
        telegram_start=_parse_bound(telegram_raw.get("start_date"), is_end=False),
        telegram_end=_parse_bound(telegram_raw.get("end_date"), is_end=True),
        news_adapters=adapters,
        web_allowlist=web_allow,
        social_platforms=platforms,
        social_allowlist=social_allow,
        page_size=page_size,
        telegram_max_pages=_optional_int(telegram_raw.get("max_pages"), "telegram.max_pages"),
        news_max_pages=_optional_int(news_raw.get("max_pages"), "news.max_pages"),
        social_max_pages=_optional_int(social_raw.get("max_pages"), "social_media.max_pages"),
        respect_robots_txt=True,
        request_delay_seconds=float(runtime.get("request_delay_seconds", 1.0)),
        max_response_bytes=int(runtime.get("max_response_bytes", 2_000_000)),
        user_agent=str(runtime.get("user_agent") or "EHS-MD-research/0.1"),
        retry=RetryPolicy(
            max_attempts=int(retry_raw.get("max_attempts", 4)),
            base_delay_seconds=float(retry_raw.get("base_delay_seconds", 1.0)),
            max_delay_seconds=float(retry_raw.get("max_delay_seconds", 60)),
            max_flood_wait_seconds=float(runtime.get("max_flood_wait_seconds", 900)),
        ),
        raw_root=root / project["paths"]["raw_data"],
        log_dir=log_dir,
        session_dir=root / "sessions",
    )


def assert_live_bound(max_pages: int | None, start: datetime | None, what: str) -> None:
    """Refuse an unbounded live run.

    A date bound or a page cap must be set so a first run cannot walk an entire
    channel or site by accident.
    """
    if max_pages is None and start is None:
        raise CollectionError(
            f"Set a start date or max_pages before a live {what} run. Dry-run does not need this bound."
        )
    if max_pages is not None and max_pages < 1:
        raise CollectionError("max_pages must be at least 1.")


def _parse_channels(items: list[Any], allowlist: tuple[str, ...]) -> list[TelegramChannel]:
    allowed = {entry.lower() for entry in allowlist}
    channels: list[TelegramChannel] = []
    for item in items:
        if isinstance(item, str):
            username = validate_public_channel_username(item)
            language = None
        elif isinstance(item, dict):
            username = validate_public_channel_username(str(item.get("username", "")))
            language = _language(item.get("language"))
        else:
            raise CollectionError("Each Telegram channel must be a username or a mapping.")
        if username.lower() not in allowed:
            raise CollectionError(
                f"{username} is not on collection.telegram_allowlist in configs/config.yaml."
            )
        channels.append(TelegramChannel(username=username, language=language))
    return channels


def _parse_news(items: list[Any], allowlist: tuple[str, ...]) -> list[NewsAdapterConfig]:
    adapters: list[NewsAdapterConfig] = []
    for item in items:
        if not isinstance(item, dict):
            raise CollectionError("Each news adapter must be a mapping.")
        selectors = item.get("selectors") or {}
        enabled = bool(item.get("enabled", False))
        domains = tuple(str(domain).lower() for domain in item.get("domains") or [])
        comments = bool(item.get("comments_permitted", False))
        adapter = NewsAdapterConfig(
            id=str(item.get("id", "")).strip(),
            enabled=enabled,
            source_name=str(item.get("source_name", "")).strip(),
            domains=domains,
            language=_language(item.get("language")),
            permission_note=str(item.get("permission_note", "")).strip(),
            listing_urls=tuple(str(url) for url in item.get("listing_urls") or []),
            link_selector=str(selectors.get("link", "")).strip(),
            title_selector=str(selectors.get("title", "")).strip(),
            body_selector=str(selectors.get("body", "")).strip(),
            date_selector=_optional_str(selectors.get("date")),
            date_attribute=_optional_str(selectors.get("date_attribute")),
            comments_permitted=comments,
            comment_selector=_optional_str(selectors.get("comment")),
            comment_author_selector=_optional_str(selectors.get("comment_author")),
            next_page_selector=_optional_str(selectors.get("next_page")),
        )
        if enabled:
            _require_enabled_news(adapter, allowlist)
        adapters.append(adapter)
    return adapters


def _require_enabled_news(adapter: NewsAdapterConfig, allowlist: tuple[str, ...]) -> None:
    if not adapter.id or not adapter.source_name or not adapter.permission_note:
        raise CollectionError("An enabled news adapter needs an id, source_name, and permission_note.")
    if not adapter.domains or not adapter.listing_urls:
        raise CollectionError(f"{adapter.id} needs domains and listing_urls before it can be enabled.")
    if not adapter.link_selector or not adapter.title_selector or not adapter.body_selector:
        raise CollectionError(f"{adapter.id} needs link, title, and body selectors.")
    if adapter.comments_permitted and not adapter.comment_selector:
        raise CollectionError(f"{adapter.id} permits comments but has no comment selector.")
    allowed = set(allowlist)
    missing = [domain for domain in adapter.domains if domain not in allowed]
    if missing:
        raise CollectionError(
            f"{adapter.id} domain is not on collection.web_domain_allowlist: {', '.join(missing)}"
        )


def _parse_social(items: list[Any], allowlist: tuple[str, ...]) -> list[SocialPlatformConfig]:
    platforms: list[SocialPlatformConfig] = []
    allowed = set(allowlist)
    for item in items:
        if not isinstance(item, dict):
            raise CollectionError("Each social platform must be a mapping.")
        enabled = bool(item.get("enabled", False))
        platform = SocialPlatformConfig(
            id=str(item.get("id", "")).strip(),
            enabled=enabled,
            platform=str(item.get("platform", "")).strip().lower(),
            access_mode=str(item.get("access_mode", "")).strip().lower(),
            source_name=str(item.get("source_name", "")).strip(),
            language=_language(item.get("language")),
            permission_note=str(item.get("permission_note", "")).strip(),
            source_url=_optional_str(item.get("source_url")),
        )
        if enabled:
            if platform.access_mode != "official_api":
                raise CollectionError(
                    f"{platform.platform or platform.id} uses access mode {platform.access_mode!r}. "
                    "Only official_api is allowed."
                )
            if not platform.id or not platform.permission_note or not platform.source_name:
                raise CollectionError("An enabled social platform needs an id, source_name, and permission_note.")
            if platform.id.lower() not in allowed and platform.platform not in allowed:
                raise CollectionError(
                    f"{platform.id} is not on collection.social_platform_allowlist."
                )
        platforms.append(platform)
    return platforms


def _language(value: Any) -> str | None:
    if value is None or value == "":
        return None
    text = str(value)
    if text not in ALLOWED_LANGUAGES:
        raise CollectionError(f"language must be one of: {', '.join(sorted(ALLOWED_LANGUAGES))}")
    return text


def _optional_str(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _optional_int(value: Any, label: str) -> int | None:
    if value is None or value == "":
        return None
    number = int(value)
    if number < 1:
        raise CollectionError(f"{label} must be at least 1.")
    return number


def _clean_list(value: Any) -> list[str]:
    if not value:
        return []
    if not isinstance(value, list):
        raise CollectionError("Allowlists must be lists.")
    return [str(item).strip() for item in value if str(item).strip()]


def _parse_bound(value: Any, *, is_end: bool) -> datetime | None:
    if value is None or value == "":
        return None
    text = str(value).strip().replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as exc:
        raise CollectionError(f"Cannot read date {value!r}. Use an ISO date or datetime.") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    parsed = parsed.astimezone(timezone.utc)
    if is_end and len(text) == 10:
        parsed = parsed + timedelta(days=1) - timedelta(microseconds=1)
    return parsed

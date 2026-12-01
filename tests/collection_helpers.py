"""Shared builders for collection tests. Nothing here is a collected post."""

from __future__ import annotations

from pathlib import Path

from ehsmd.collection.settings import CollectionSettings, parse_collection_settings


def make_settings(
    root: Path,
    *,
    channels: list[object] | None = None,
    telegram_allow: list[str] | None = None,
    adapters: list[dict] | None = None,
    web_allow: list[str] | None = None,
    platforms: list[dict] | None = None,
    social_allow: list[str] | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    page_size: int = 10,
    telegram_max_pages: int | None = None,
    news_max_pages: int | None = None,
    social_max_pages: int | None = None,
) -> CollectionSettings:
    project = {
        "collection": {
            "telegram_allowlist": telegram_allow or [],
            "web_domain_allowlist": web_allow or [],
            "social_platform_allowlist": social_allow or [],
            "respect_robots_txt": True,
            "overwrite_raw_data": False,
        },
        "paths": {"raw_data": "data/raw"},
    }
    collection = {
        "telegram": {
            "channels": channels or [],
            "start_date": start_date,
            "end_date": end_date,
            "page_size": page_size,
            "max_pages": telegram_max_pages,
        },
        "news": {"adapters": adapters or [], "max_pages": news_max_pages},
        "social_media": {"platforms": platforms or [], "max_pages": social_max_pages},
        "runtime": {
            "request_delay_seconds": 0,
            "max_response_bytes": 2000000,
            "max_flood_wait_seconds": 30,
            "user_agent": "EHS-MD-research/0.1",
            "retry": {
                "max_attempts": 3,
                "base_delay_seconds": 1,
                "max_delay_seconds": 5,
            },
            "log_dir": "logs/collection",
        },
    }
    return parse_collection_settings(project, collection, root)

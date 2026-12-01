"""News collection with configurable CSS adapters and BeautifulSoup.

Fetching uses the HTTP client in ``http_fetch.py``. Parsing does not execute
page scripts. Comments are stored only when the adapter says they are permitted,
and author nodes are removed before the comment text is read.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import datetime
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from ehsmd import __version__
from ehsmd.collection.http_fetch import FetchResult, HttpxNewsFetcher
from ehsmd.collection.records import (
    CollectedRecord,
    CollectionError,
    isoformat,
    make_record_id,
    text_fingerprint,
    utc_now,
)
from ehsmd.collection.settings import CollectionSettings, NewsAdapterConfig, assert_live_bound
from ehsmd.collection.stats import CollectionStats, write_stats
from ehsmd.collection.store import RawCollectionStore
from ehsmd.collection.web import WebCollectionError, assert_web_source_allowed
from ehsmd.preprocessing import detect_script


def collect_news(
    settings: CollectionSettings,
    *,
    dry_run: bool,
    fetcher: object | None = None,
    max_pages: int | None = None,
    sleep: Callable[[float], None] | None = None,
    now: Callable[[], datetime] | None = None,
    logger: logging.Logger | None = None,
) -> CollectionStats:
    """Collect enabled news adapters.

    A dry run with no fetcher checks the adapter configuration and does not
    request any page. Tests pass a fetcher that returns synthetic HTML.
    """
    import time

    logger = logger or logging.getLogger("ehsmd.collection.news")
    sleep = sleep or time.sleep
    now = now or utc_now
    enabled = [adapter for adapter in settings.news_adapters if adapter.enabled]
    if not enabled:
        raise WebCollectionError(
            "No enabled news adapters. Add a permitted site to configs/collection.yaml "
            "and its domain to collection.web_domain_allowlist. See docs/collection_guide.md."
        )
    for adapter in enabled:
        for url in adapter.listing_urls:
            assert_web_source_allowed(url, list(adapter.domains))
            assert_web_source_allowed(url, list(settings.web_allowlist))

    page_cap = settings.news_max_pages if max_pages is None else max_pages
    stats = CollectionStats(source_type="news", dry_run=dry_run, sources=len(enabled))
    if not dry_run:
        assert_live_bound(page_cap, None, "news")
    if dry_run and fetcher is None:
        stats.note = "Dry run only. No site was requested and no raw file was written."
        write_stats(stats, settings.log_dir, "news-dry-run")
        return stats

    for adapter in enabled:
        adapter_fetcher = fetcher
        owns_fetcher = False
        if adapter_fetcher is None:
            adapter_fetcher = HttpxNewsFetcher(
                allowlist=list(adapter.domains),
                user_agent=settings.user_agent,
                policy=settings.retry,
                max_bytes=settings.max_response_bytes,
                sleep=sleep,
            )
            owns_fetcher = True
        try:
            _collect_adapter(
                settings,
                adapter,
                fetcher=adapter_fetcher,
                stats=stats,
                dry_run=dry_run,
                page_cap=page_cap,
                sleep=sleep,
                now=now,
                logger=logger,
            )
        finally:
            if owns_fetcher:
                adapter_fetcher.close()
    if dry_run:
        stats.note = "Dry run parsed the injected pages and wrote no raw file."
    write_stats(stats, settings.log_dir, "news")
    return stats


def parse_listing(html: str, page_url: str, adapter: NewsAdapterConfig) -> tuple[list[str], str | None]:
    """Return article URLs and an optional next listing URL from one listing page."""
    soup = BeautifulSoup(html, "html.parser")
    urls: list[str] = []
    for node in soup.select(adapter.link_selector):
        href = node.get("href")
        if not isinstance(href, str):
            continue
        href = href.strip()
        if not href or href.startswith(("#", "mailto:", "javascript:", "tel:")):
            continue
        urls.append(urljoin(page_url, href))
    next_url = None
    if adapter.next_page_selector:
        next_node = soup.select_one(adapter.next_page_selector)
        if next_node is not None:
            href = next_node.get("href")
            if isinstance(href, str) and href.strip():
                next_url = urljoin(page_url, href.strip())
    return urls, next_url


def parse_article(html: str, adapter: NewsAdapterConfig) -> dict[str, object] | None:
    """Extract title, body, date, and permitted comment text.

    HTML tags are not stored. The text inside the configured body node is
    stored without a language guess and without author fields.
    """
    soup = BeautifulSoup(html, "html.parser")
    title_node = soup.select_one(adapter.title_selector)
    body_node = soup.select_one(adapter.body_selector)
    if title_node is None or body_node is None:
        return None
    title = title_node.get_text(" ", strip=False).strip()
    body = body_node.get_text("\n", strip=False).strip()
    if not title or not body:
        return None
    published = _published_at(soup, adapter)
    comments: list[str] = []
    if adapter.comments_permitted and adapter.comment_selector:
        for node in soup.select(adapter.comment_selector):
            if adapter.comment_author_selector:
                for author in node.select(adapter.comment_author_selector):
                    author.decompose()
            text = node.get_text("\n", strip=False).strip()
            if text:
                comments.append(text)
    return {"title": title, "body": body, "published": published, "comments": comments}


def _collect_adapter(
    settings: CollectionSettings,
    adapter: NewsAdapterConfig,
    *,
    fetcher: object,
    stats: CollectionStats,
    dry_run: bool,
    page_cap: int | None,
    sleep: Callable[[float], None],
    now: Callable[[], datetime],
    logger: logging.Logger,
) -> None:
    store = RawCollectionStore(settings.raw_root / "news", adapter.id)
    index = store.load_index()
    queue = list(adapter.listing_urls)
    visited: set[str] = set()
    pages = 0
    while queue and (page_cap is None or pages < page_cap):
        listing_url = queue.pop(0)
        if listing_url in visited:
            continue
        visited.add(listing_url)
        try:
            assert_web_source_allowed(listing_url, list(adapter.domains))
            listing = _fetch(fetcher, listing_url)
        except (CollectionError, WebCollectionError) as exc:
            _count_failure(stats, exc)
            logger.info("Listing skipped: %s", exc)
            continue
        pages += 1
        stats.pages += 1
        article_urls, next_url = parse_listing(listing.text, listing.final_url, adapter)
        if next_url and (page_cap is None or pages < page_cap):
            queue.append(next_url)
        for article_url in article_urls[: settings.page_size]:
            _collect_article(
                settings,
                adapter,
                article_url,
                fetcher=fetcher,
                store=store,
                index_ids=index.record_ids,
                index_hashes=index.text_fingerprints,
                stats=stats,
                dry_run=dry_run,
                now=now,
                logger=logger,
            )
            if settings.request_delay_seconds > 0:
                sleep(settings.request_delay_seconds)
        if not dry_run:
            store.save_state(
                {
                    "source_type": "news",
                    "source_key": adapter.id,
                    "allowlist_entry": list(adapter.domains),
                    "last_listing_url": listing.final_url,
                    "tool_version": __version__,
                    "updated_at": isoformat(now()),
                }
            )
        if settings.request_delay_seconds > 0:
            sleep(settings.request_delay_seconds)


def _collect_article(
    settings: CollectionSettings,
    adapter: NewsAdapterConfig,
    article_url: str,
    *,
    fetcher: object,
    store: RawCollectionStore,
    index_ids: set[str],
    index_hashes: set[str],
    stats: CollectionStats,
    dry_run: bool,
    now: Callable[[], datetime],
    logger: logging.Logger,
) -> None:
    host = urlparse(article_url).hostname or ""
    if host.lower() not in set(adapter.domains):
        stats.skipped_permission += 1
        logger.info("Skipped off-adapter URL %s", article_url)
        return
    native_id = article_url
    record_id = make_record_id("news", adapter.id, native_id)
    if record_id in index_ids:
        stats.duplicates += 1
        return
    try:
        result = _fetch(fetcher, article_url)
        parsed = parse_article(result.text, adapter)
    except (CollectionError, WebCollectionError) as exc:
        _count_failure(stats, exc)
        logger.info("Article skipped: %s", exc)
        return
    stats.fetched += 1
    if parsed is None:
        stats.skipped_empty += 1
        return
    body = str(parsed["body"])
    fingerprint = text_fingerprint(body)
    if fingerprint in index_hashes:
        stats.identical_text += 1
    collected_at = isoformat(now()) or ""
    article = CollectedRecord(
        record_id=record_id,
        source_type="news",
        source_name=adapter.source_name,
        source_url=result.final_url,
        collected_at=collected_at,
        published_at=isoformat(parsed["published"]) if isinstance(parsed["published"], datetime) else None,
        language=adapter.language,
        title=str(parsed["title"]),
        text=body,
        content_role="article",
        parent_record_id=None,
        native_id=native_id,
        metadata={
            "permission_note": adapter.permission_note,
            "script": detect_script(body).label,
            "text_sha256": fingerprint,
            "domain": host.lower(),
        },
    )
    comments = _comment_records(adapter, article, parsed["comments"], collected_at)
    records = [article, *comments]
    for record in records:
        index_ids.add(record.record_id)
        fingerprint_value = record.metadata.get("text_sha256")
        if isinstance(fingerprint_value, str):
            index_hashes.add(fingerprint_value)
    if dry_run:
        stats.would_write += len(records)
        return
    stats.written += store.append(records)
    stats.output_files = [str(store.jsonl_path), str(store.csv_path)]


def _comment_records(
    adapter: NewsAdapterConfig,
    article: CollectedRecord,
    comments: object,
    collected_at: str,
) -> list[CollectedRecord]:
    if not adapter.comments_permitted or not isinstance(comments, list):
        return []
    records: list[CollectedRecord] = []
    for text in comments:
        if not isinstance(text, str) or not text.strip():
            continue
        fingerprint = text_fingerprint(text)
        native_id = f"{article.native_id}#comment-{fingerprint[:16]}"
        records.append(
            CollectedRecord(
                record_id=make_record_id("news", adapter.id, native_id),
                source_type="news",
                source_name=adapter.source_name,
                source_url=article.source_url,
                collected_at=collected_at,
                published_at=None,
                language=adapter.language,
                title=None,
                text=text,
                content_role="comment",
                parent_record_id=article.record_id,
                native_id=native_id,
                metadata={
                    "permission_note": adapter.permission_note,
                    "script": detect_script(text).label,
                    "text_sha256": fingerprint,
                },
            )
        )
    return records


def _fetch(fetcher: object, url: str) -> FetchResult:
    fetch = getattr(fetcher, "fetch", None)
    if fetch is None:
        raise CollectionError("News fetcher has no fetch method.")
    result = fetch(url)
    if not isinstance(result, FetchResult):
        raise CollectionError(f"Fetcher returned an unexpected result for {url}")
    return result


def _published_at(soup: BeautifulSoup, adapter: NewsAdapterConfig) -> datetime | None:
    if not adapter.date_selector:
        return None
    node = soup.select_one(adapter.date_selector)
    if node is None:
        return None
    raw = node.get(adapter.date_attribute) if adapter.date_attribute else None
    if not isinstance(raw, str) or not raw.strip():
        raw = node.get_text(" ", strip=True)
    return _parse_page_datetime(raw)


def _parse_page_datetime(value: str) -> datetime | None:
    from datetime import timezone

    text = value.strip().replace("Z", "+00:00")
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _count_failure(stats: CollectionStats, exc: Exception) -> None:
    message = str(exc).lower()
    if "robots.txt" in message or "allowlist" in message or "disallows" in message:
        stats.skipped_permission += 1
    else:
        stats.errors += 1

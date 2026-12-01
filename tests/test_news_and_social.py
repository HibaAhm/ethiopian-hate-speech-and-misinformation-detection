"""News and social collector tests. HTML and comments are synthetic."""

from datetime import datetime, timezone
from pathlib import Path

import httpx
import pytest

from ehsmd.collection.http_fetch import FetchResult, HttpxNewsFetcher
from ehsmd.collection.news import collect_news, parse_article
from ehsmd.collection.records import CollectionError
from ehsmd.collection.retry import RetryPolicy
from ehsmd.collection.settings import NewsAdapterConfig
from ehsmd.collection.social import (
    SOCIAL_CLIENTS,
    SocialComment,
    SocialPage,
    SocialPermissionError,
    collect_social,
)
from ehsmd.collection.web import WebCollectionError
from tests.collection_helpers import make_settings

LISTING = """
<html><body>
  <div class="story"><a href="/articles/1">One</a></div>
  <div class="story"><a href="https://other.test/secret">Off site</a></div>
  <a class="next" href="/page/2">Next</a>
</body></html>
"""

ARTICLE = """
<html><body>
  <h1>Synthetic title</h1>
  <time datetime="2024-05-01T00:00:00+00:00"></time>
  <div class="body">ሰላም</div>
  <div class="comment"><span class="author">Person</span>Akkam</div>
</body></html>
"""

SECOND = """
<html><body>
  <h1>Second</h1>
  <div class="body">Hello ሰላም</div>
</body></html>
"""


class MapFetcher:
    def __init__(self, pages: dict[str, str]) -> None:
        self.pages = pages
        self.calls: list[str] = []

    def fetch(self, url: str) -> FetchResult:
        self.calls.append(url)
        if url not in self.pages:
            raise CollectionError(f"not in fixture: {url}")
        return FetchResult(url=url, final_url=url, status_code=200, text=self.pages[url])

    def close(self) -> None:
        return None


def test_news_collection_keeps_public_text_and_skips_authors(tmp_path: Path) -> None:
    settings = _news_settings(tmp_path, comments=True)
    fetcher = MapFetcher(
        {
            "https://example.test/news": LISTING,
            "https://example.test/articles/1": ARTICLE,
            "https://example.test/page/2": "<html><body><div class='story'><a href='/articles/2'>Two</a></div></body></html>",
            "https://example.test/articles/2": SECOND,
        }
    )
    stats = collect_news(
        settings,
        dry_run=False,
        fetcher=fetcher,
        max_pages=2,
        sleep=lambda _seconds: None,
        now=_clock,
    )
    assert stats.written == 3
    raw = (tmp_path / "data" / "raw" / "news" / "example-news.jsonl").read_text(encoding="utf-8")
    assert "ሰላም" in raw
    assert "Akkam" in raw
    assert "Person" not in raw
    assert "other.test" not in raw
    assert stats.skipped_permission == 1
    again = collect_news(
        settings,
        dry_run=False,
        fetcher=fetcher,
        max_pages=1,
        sleep=lambda _seconds: None,
        now=_clock,
    )
    assert again.duplicates >= 1
    assert again.written == 0


def test_comments_are_omitted_when_the_adapter_does_not_permit_them(tmp_path: Path) -> None:
    settings = _news_settings(tmp_path, comments=False)
    fetcher = MapFetcher(
        {"https://example.test/news": LISTING, "https://example.test/articles/1": ARTICLE}
    )
    collect_news(settings, dry_run=False, fetcher=fetcher, max_pages=1, sleep=lambda _seconds: None, now=_clock)
    raw = (tmp_path / "data" / "raw" / "news" / "example-news.jsonl").read_text(encoding="utf-8")
    assert "Akkam" not in raw
    assert "Person" not in raw


def test_news_dry_run_writes_nothing(tmp_path: Path) -> None:
    settings = _news_settings(tmp_path, comments=False)
    stats = collect_news(settings, dry_run=True, sleep=lambda _seconds: None)
    assert stats.written == 0
    assert not (tmp_path / "data" / "raw" / "news").exists()


def test_robots_disallow_and_rate_limit(tmp_path: Path) -> None:
    waits: list[float] = []
    requested: list[str] = []

    def blocked(request: httpx.Request) -> httpx.Response:
        requested.append(request.url.path)
        return httpx.Response(200, text="User-agent: *\nDisallow: /\n")

    fetcher = _http_fetcher(blocked, waits)
    with pytest.raises(CollectionError, match="robots.txt"):
        fetcher.fetch("https://example.test/articles/1")
    assert requested == ["/robots.txt"]
    fetcher.close()

    calls = {"article": 0}

    def limited(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /\n")
        calls["article"] += 1
        if calls["article"] == 1:
            return httpx.Response(429, headers={"Retry-After": "0"}, text="wait")
        return httpx.Response(200, text="ok")

    fetcher = _http_fetcher(limited, waits)
    result = fetcher.fetch("https://example.test/articles/1")
    fetcher.close()
    assert result.text == "ok"
    assert 0 in waits


def test_redirect_off_the_allowlist_is_refused() -> None:
    def redirect(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /\n")
        return httpx.Response(302, headers={"Location": "https://other.test/hidden"})

    fetcher = _http_fetcher(redirect, [])
    with pytest.raises(WebCollectionError, match="allowlist"):
        fetcher.fetch("https://example.test/articles/1")
    fetcher.close()


def test_social_official_client_stores_comments_without_accounts(tmp_path: Path) -> None:
    settings = make_settings(
        tmp_path,
        platforms=[
            {
                "id": "example-api",
                "enabled": True,
                "platform": "example",
                "access_mode": "official_api",
                "source_name": "Example API",
                "language": "om",
                "permission_note": "Official API terms allow public comments for this study.",
                "source_url": "https://example.test/post",
            }
        ],
        social_allow=["example-api"],
        social_max_pages=2,
    )

    class FakeApi:
        def fetch_page(self, *, cursor: str | None, page_size: int) -> SocialPage:
            if cursor is None:
                return SocialPage(
                    comments=[
                        SocialComment("c1", "Akkam", _clock(), "https://example.test/post", None),
                        SocialComment("c2", "   ", None, None, None),
                    ],
                    next_cursor="page-2",
                )
            return SocialPage(
                comments=[SocialComment("c1", "Akkam", _clock(), "https://example.test/post", None)],
                next_cursor=None,
            )

    stats = collect_social(
        settings,
        dry_run=False,
        clients={"example-api": FakeApi()},
        sleep=lambda _seconds: None,
        now=_clock,
    )
    assert stats.written == 1
    assert stats.duplicates == 1
    assert stats.skipped_empty == 1
    raw = (tmp_path / "data" / "raw" / "social_media" / "example-api.jsonl").read_text(encoding="utf-8")
    assert "Akkam" in raw
    assert "username" not in raw
    dry = collect_social(settings, dry_run=True, sleep=lambda _seconds: None)
    assert dry.written == 0
    assert SOCIAL_CLIENTS == {}


def test_social_without_a_client_refuses_a_live_run(tmp_path: Path) -> None:
    settings = make_settings(
        tmp_path,
        platforms=[
            {
                "id": "example-api",
                "enabled": True,
                "platform": "example",
                "access_mode": "official_api",
                "source_name": "Example API",
                "permission_note": "Official API terms.",
            }
        ],
        social_allow=["example-api"],
    )
    with pytest.raises(SocialPermissionError, match="official API client"):
        collect_social(settings, dry_run=False, max_pages=1, sleep=lambda _seconds: None)


def test_parse_article_returns_none_without_a_body() -> None:
    adapter = NewsAdapterConfig(
        id="example",
        enabled=True,
        source_name="Example",
        domains=("example.test",),
        language=None,
        permission_note="test",
        listing_urls=("https://example.test/",),
        link_selector="a",
        title_selector="h1",
        body_selector=".missing",
        date_selector=None,
        date_attribute=None,
        comments_permitted=False,
        comment_selector=None,
        comment_author_selector=None,
        next_page_selector=None,
    )
    assert parse_article("<html><h1>Title</h1></html>", adapter) is None


def _news_settings(root: Path, *, comments: bool):
    return make_settings(
        root,
        adapters=[
            {
                "id": "example-news",
                "enabled": True,
                "source_name": "Example News",
                "domains": ["example.test"],
                "language": "am",
                "permission_note": "Permission recorded for this synthetic adapter.",
                "listing_urls": ["https://example.test/news"],
                "comments_permitted": comments,
                "selectors": {
                    "link": ".story a",
                    "title": "h1",
                    "body": ".body",
                    "date": "time",
                    "date_attribute": "datetime",
                    "comment": ".comment" if comments else None,
                    "comment_author": ".author" if comments else None,
                    "next_page": ".next",
                },
            }
        ],
        web_allow=["example.test"],
    )


def _http_fetcher(handler, waits: list[float]) -> HttpxNewsFetcher:
    return HttpxNewsFetcher(
        allowlist=["example.test"],
        user_agent="EHS-MD-research/0.1",
        policy=RetryPolicy(3, 1, 5, 30),
        max_bytes=1000,
        sleep=waits.append,
        transport=httpx.MockTransport(handler),
    )


def _clock() -> datetime:
    return datetime(2024, 6, 1, tzinfo=timezone.utc)

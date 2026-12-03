"""News registry collector. Synthetic articles only. No network."""

from __future__ import annotations

import json

import pytest

from collection.news.news_collector import NewsCollectorError, NewsSource, PublicArticle, collect_approved_news

ALLOW = "User-agent: *\nAllow: /\n"
DENY = "User-agent: *\nDisallow: /\n"


class FakeReader:
    def __init__(self, articles: list[PublicArticle]) -> None:
        self.articles = articles
        self.calls = 0

    def iter_articles(self, source: NewsSource):
        self.calls += 1
        return list(self.articles)


def _write_registry(root, rows: list[str]) -> None:
    path = root / "data" / "source_registry" / "news_sources.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    header = "source_name,website_url,language,source_type,permission_status,approval_status,notes\n"
    path.write_text(header + "".join(row if row.endswith("\n") else row + "\n" for row in rows), encoding="utf-8")


def _article(url: str = "https://example.test/a", text: str = "Article body") -> PublicArticle:
    return PublicArticle(
        url=url,
        title="Headline",
        text=text,
        publication_date="2024-06-01",
        publisher="Example News",
    )


def test_pending_source_is_not_read(tmp_path) -> None:
    _write_registry(
        tmp_path,
        ["Example News,https://example.test/,am,news,not_reviewed,pending,waiting"],
    )
    reader = FakeReader([_article()])
    with pytest.raises(NewsCollectorError, match="No news source"):
        collect_approved_news(tmp_path, reader=reader, robots_txt=ALLOW)
    assert reader.calls == 0


def test_named_pending_or_missing_source_does_not_read(tmp_path) -> None:
    _write_registry(
        tmp_path,
        ["Example News,https://example.test/,am,news,not_reviewed,pending,waiting"],
    )
    reader = FakeReader([_article()])
    with pytest.raises(NewsCollectorError, match="not approved"):
        collect_approved_news(tmp_path, reader=reader, source="Example News", robots_txt=ALLOW)
    with pytest.raises(NewsCollectorError, match="not in"):
        collect_approved_news(tmp_path, reader=reader, source="Missing News", robots_txt=ALLOW)
    assert reader.calls == 0


def test_approval_without_permission_review_is_rejected(tmp_path) -> None:
    _write_registry(
        tmp_path,
        ["Example News,https://example.test/,om,news,not_reviewed,approved,no terms review"],
    )
    reader = FakeReader([_article()])
    with pytest.raises(NewsCollectorError, match="permission_status"):
        collect_approved_news(tmp_path, reader=reader, source="Example News", robots_txt=ALLOW)
    assert reader.calls == 0


def test_dry_run_reports_the_source_and_writes_nothing(tmp_path) -> None:
    _write_registry(
        tmp_path,
        ["Example News,https://example.test/,en,news, Reviewed_Allowed , Approved ,ready"],
    )
    reader = FakeReader([_article()])
    plan = collect_approved_news(tmp_path, reader=reader, dry_run=True)
    assert plan["dry_run"] is True
    assert plan["sources"] == ["Example News"]
    assert plan["written"] == 0
    assert plan["output_files"] == ["data/raw/news/example-news.jsonl"]
    assert reader.calls == 0
    assert not (tmp_path / "data" / "raw" / "news").exists()


def test_robots_disallow_and_duplicates(tmp_path) -> None:
    _write_registry(
        tmp_path,
        ["Example News,https://example.test/,am,news,reviewed_allowed,approved,ready"],
    )
    reader = FakeReader([_article(), _article(), _article("https://example.test/b", "Second body")])
    blocked = collect_approved_news(tmp_path, reader=reader, robots_txt=DENY)
    assert blocked["written"] == 0
    assert blocked["skipped_robots"] == 3
    assert not (tmp_path / "data" / "raw" / "news" / "example-news.jsonl").exists()

    pauses: list[float] = []
    saved = collect_approved_news(tmp_path, reader=reader, robots_txt=ALLOW, pause_seconds=1, sleep=pauses.append)
    assert saved["written"] == 2
    assert saved["duplicates"] == 1
    assert pauses == [1, 1]
    path = tmp_path / "data" / "raw" / "news" / "example-news.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert rows[0]["text"] == "Article body"
    assert rows[0]["publisher"] == "Example News"
    assert rows[0]["language"] == "am"
    again = collect_approved_news(tmp_path, reader=reader, robots_txt=ALLOW)
    assert again["written"] == 0
    assert again["duplicates"] == 3


def test_restricted_article_is_not_stored(tmp_path) -> None:
    _write_registry(
        tmp_path,
        ["Example News,https://example.test/,am,news,reviewed_allowed,approved,ready"],
    )
    hidden = PublicArticle(
        url="https://example.test/paywalled",
        title="Hidden",
        text="subscriber text",
        publication_date="2024-06-01",
        restricted=True,
    )
    counts = collect_approved_news(tmp_path, reader=FakeReader([hidden]), robots_txt=ALLOW)
    assert counts["written"] == 0
    assert counts["skipped_restricted"] == 1
    assert not (tmp_path / "data" / "raw" / "news").exists()


def test_malformed_registry_and_limit(tmp_path) -> None:
    path = tmp_path / "data" / "source_registry" / "news_sources.csv"
    path.parent.mkdir(parents=True)
    path.write_text("source_name,website_url\nExample,https://example.test/\n", encoding="utf-8")
    with pytest.raises(NewsCollectorError, match="columns"):
        collect_approved_news(tmp_path, dry_run=True)

    _write_registry(tmp_path, ["Example News,https://example.test/,zz,news,not_reviewed,pending,bad"])
    with pytest.raises(NewsCollectorError, match="language"):
        collect_approved_news(tmp_path, dry_run=True)

    _write_registry(tmp_path, ["Example News,not-a-url,am,news,reviewed_allowed,approved,bad url"])
    with pytest.raises(NewsCollectorError, match="website_url"):
        collect_approved_news(tmp_path, dry_run=True)

    _write_registry(
        tmp_path,
        ["Example News,https://example.test/,am,news,reviewed_allowed,approved,ready"],
    )
    with pytest.raises(NewsCollectorError, match="at most 20"):
        collect_approved_news(tmp_path, reader=FakeReader([]), robots_txt=ALLOW, max_articles=21)


def test_live_command_does_not_download_without_a_reader(tmp_path) -> None:
    _write_registry(
        tmp_path,
        ["Example News,https://example.test/,am,news,reviewed_allowed,approved,ready"],
    )
    with pytest.raises(NewsCollectorError, match="Live news download is disabled"):
        collect_approved_news(tmp_path, source="Example News")

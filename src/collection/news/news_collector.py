"""Collect public news articles listed as approved and permission-reviewed.

The registry is ``data/source_registry/news_sources.csv``. A row is eligible
only when ``approval_status`` is ``approved`` and ``permission_status`` is
``reviewed_allowed``, after trimming whitespace and ignoring case. Pending
rows are not requested. This module does not change the registry, does not
bypass a login or paywall, and does not turn robots.txt off.

The command-line entry point does not download pages. Tests and a future
reviewed fetcher pass a reader in. Live crawling stays off until that reader
exists and the registry row has been approved.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Protocol
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

from ehsmd.config import project_root

TEST_MODE_LIMIT = 20
REGISTRY_FIELDS = (
    "source_name",
    "website_url",
    "language",
    "source_type",
    "permission_status",
    "approval_status",
    "notes",
)
ALLOWED_LANGUAGES = {"", "am", "om", "en", "mixed", "unknown"}
_SLUG_RE = re.compile(r"[^a-z0-9]+")


class NewsCollectorError(RuntimeError):
    """Raised when news collection cannot start or continue safely."""


@dataclass(frozen=True)
class NewsSource:
    """One news registry row."""

    source_name: str
    website_url: str
    language: str
    source_type: str
    permission_status: str
    approval_status: str
    notes: str


@dataclass(frozen=True)
class PublicArticle:
    """One public article. No author account or subscriber text is included."""

    url: str
    title: str
    text: str
    publication_date: str
    publisher: str = ""
    restricted: bool = False


class PublicArticleReader(Protocol):
    """Supplied by tests. The command line does not open a network reader."""

    def iter_articles(self, source: NewsSource) -> Iterable[PublicArticle]:
        """Yield public articles for one approved source."""


def collect_approved_news(
    root: Path | None = None,
    *,
    reader: PublicArticleReader | None = None,
    source: str | None = None,
    dry_run: bool = False,
    max_articles: int = TEST_MODE_LIMIT,
    robots_txt: str | None = None,
    pause_seconds: float = 0,
    sleep=None,
) -> dict[str, object]:
    """Append new public articles for eligible registry rows.

    ``dry_run`` reports the selected sources and does not read articles.
    ``robots_txt`` is required before any article is stored. A missing or
    disallowing robots rule skips that article.
    """
    root = root or project_root()
    limit = _test_mode_limit(max_articles)
    sources = sources_for_run(root / "data" / "source_registry" / "news_sources.csv", source)
    if dry_run:
        return {
            "dry_run": True,
            "sources": [item.source_name for item in sources],
            "max_articles": limit,
            "written": 0,
            "output_files": [f"data/raw/news/{_slug(item.source_name)}.jsonl" for item in sources],
        }
    if reader is None:
        raise NewsCollectorError(
            "Live news download is disabled. No page was requested. "
            "A source must be approved after permission review before a fetcher is added."
        )
    if robots_txt is None:
        raise NewsCollectorError("robots.txt was not supplied. Refusing to store articles.")
    counts: dict[str, object] = {
        "dry_run": False,
        "sources": 0,
        "written": 0,
        "duplicates": 0,
        "skipped_empty": 0,
        "skipped_restricted": 0,
        "skipped_robots": 0,
    }
    for selected in sources:
        written, duplicates, empty, restricted, blocked = _collect_source(
            root,
            reader,
            selected,
            limit=limit,
            robots_txt=robots_txt,
            pause_seconds=pause_seconds,
            sleep=sleep,
        )
        counts["sources"] += 1
        counts["written"] += written
        counts["duplicates"] += duplicates
        counts["skipped_empty"] += empty
        counts["skipped_restricted"] += restricted
        counts["skipped_robots"] += blocked
    return counts


def sources_for_run(path: Path, source: str | None) -> list[NewsSource]:
    """Choose eligible rows without requesting a website."""
    rows = _load_registry(path)
    if source is None:
        eligible = [row for row in rows if _is_eligible(row)]
        if not eligible:
            raise NewsCollectorError(
                "No news source is both approved and permission-reviewed in "
                "data/source_registry/news_sources.csv. No pages were requested."
            )
        return eligible
    requested = source.strip()
    match = next((row for row in rows if row.source_name.casefold() == requested.casefold()), None)
    if match is None:
        raise NewsCollectorError(
            f"{requested} is not in data/source_registry/news_sources.csv. No pages were requested."
        )
    if match.approval_status != "approved":
        raise NewsCollectorError(
            f"{match.source_name} has approval_status {match.approval_status}, not approved. "
            "No pages were requested."
        )
    if match.permission_status != "reviewed_allowed":
        raise NewsCollectorError(
            f"{match.source_name} has permission_status {match.permission_status}, "
            "not reviewed_allowed. No pages were requested."
        )
    return [match]


def robots_allow(robots_txt: str, url: str, user_agent: str = "*") -> bool:
    """Return whether ``user_agent`` may fetch ``url`` under the supplied robots.txt."""
    parser = RobotFileParser()
    parser.parse(robots_txt.splitlines())
    return parser.can_fetch(user_agent, url)


def _is_eligible(row: NewsSource) -> bool:
    return row.approval_status == "approved" and row.permission_status == "reviewed_allowed"


def _load_registry(path: Path) -> list[NewsSource]:
    if not path.is_file():
        raise NewsCollectorError(f"News source registry is missing: {path.as_posix()}")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or tuple(name.strip() for name in reader.fieldnames) != REGISTRY_FIELDS:
            raise NewsCollectorError(
                "news_sources.csv must have columns "
                + ", ".join(REGISTRY_FIELDS)
                + "."
            )
        loaded: list[NewsSource] = []
        for line_number, row in enumerate(reader, start=2):
            name = (row.get("source_name") or "").strip()
            if not name:
                continue
            language = (row.get("language") or "").strip().casefold()
            if language not in ALLOWED_LANGUAGES:
                raise NewsCollectorError(
                    f"Row {line_number} has language {language!r}. "
                    "Use am, om, en, mixed, unknown, or leave it empty."
                )
            website = (row.get("website_url") or "").strip()
            status = (row.get("approval_status") or "").strip().casefold()
            permission = (row.get("permission_status") or "").strip().casefold()
            if status == "approved" or permission == "reviewed_allowed":
                _require_public_url(website, line_number)
            loaded.append(
                NewsSource(
                    source_name=name,
                    website_url=website,
                    language=language,
                    source_type=(row.get("source_type") or "").strip(),
                    permission_status=permission,
                    approval_status=status,
                    notes=(row.get("notes") or "").strip(),
                )
            )
    return loaded


def _require_public_url(url: str, line_number: int) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password:
        raise NewsCollectorError(
            f"Row {line_number} needs a public http or https website_url before it can be approved."
        )


def _collect_source(
    root: Path,
    reader: PublicArticleReader,
    source: NewsSource,
    *,
    limit: int,
    robots_txt: str,
    pause_seconds: float,
    sleep,
) -> tuple[int, int, int, int, int]:
    destination = root / "data" / "raw" / "news" / f"{_slug(source.source_name)}.jsonl"
    _refuse_benchmark_path(root, destination)
    seen = _load_article_ids(destination)
    room = limit - len(seen)
    if room <= 0:
        return 0, 0, 0, 0, 0
    written = duplicates = empty = restricted = blocked = 0
    collected_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    handle = None
    try:
        for article in reader.iter_articles(source):
            if written >= room:
                break
            if article.restricted:
                restricted += 1
                continue
            url = article.url.strip()
            if not robots_allow(robots_txt, url):
                blocked += 1
                continue
            if not article.text.strip() or not article.title.strip():
                empty += 1
                continue
            article_id = hashlib.sha256(url.encode("utf-8")).hexdigest()
            if article_id in seen:
                duplicates += 1
                continue
            record = {
                "article_id": article_id,
                "source_name": source.source_name,
                "publisher": article.publisher or source.source_name,
                "title": article.title,
                "text": article.text,
                "url": url,
                "publication_date": article.publication_date,
                "language": source.language,
                "collection_date": collected_at,
            }
            if handle is None:
                destination.parent.mkdir(parents=True, exist_ok=True)
                handle = destination.open("a", encoding="utf-8", newline="\n")
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            seen.add(article_id)
            written += 1
            if pause_seconds > 0 and sleep is not None:
                sleep(pause_seconds)
    finally:
        if handle is not None:
            handle.close()
    return written, duplicates, empty, restricted, blocked


def _load_article_ids(path: Path) -> set[str]:
    found: set[str] = set()
    if not path.is_file():
        return found
    with path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise NewsCollectorError(
                    f"Refusing to append to a damaged news file at line {line_number}: {path.as_posix()}"
                ) from exc
            article_id = item.get("article_id")
            if isinstance(article_id, str) and article_id:
                found.add(article_id)
    return found


def _slug(source_name: str) -> str:
    slug = _SLUG_RE.sub("-", source_name.casefold()).strip("-")
    if not slug:
        raise NewsCollectorError(f"{source_name!r} cannot be used as a file name.")
    return slug


def _refuse_benchmark_path(root: Path, destination: Path) -> None:
    benchmark = (root / "data" / "raw" / "huggingface").resolve()
    resolved = destination.resolve()
    if benchmark in resolved.parents or resolved == benchmark:
        raise NewsCollectorError("Refusing to write news output into the benchmark dataset folder.")


def _test_mode_limit(max_articles: int) -> int:
    if not isinstance(max_articles, int) or isinstance(max_articles, bool) or max_articles < 1:
        raise NewsCollectorError("max_articles must be a positive integer.")
    if max_articles > TEST_MODE_LIMIT:
        raise NewsCollectorError(
            f"Test mode collects at most {TEST_MODE_LIMIT} articles per approved source."
        )
    return max_articles


def main(argv: list[str] | None = None) -> int:
    """Report eligible news sources. This command does not download pages."""
    parser = argparse.ArgumentParser(
        description="Report approved news sources. This command does not download pages."
    )
    parser.add_argument("--source", default=None, help="Report one registry source name.")
    parser.add_argument("--dry-run", action="store_true", help="Report eligible sources and do not download pages.")
    parser.add_argument("--max-articles", type=int, default=TEST_MODE_LIMIT)
    args = parser.parse_args(argv)
    try:
        if not args.dry_run:
            raise NewsCollectorError(
                "Live news download is disabled. Re-run with --dry-run. No page was requested."
            )
        counts = collect_approved_news(max_articles=args.max_articles, source=args.source, dry_run=True)
    except NewsCollectorError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps({"ok": True, **counts}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

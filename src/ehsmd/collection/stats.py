"""Run statistics for one collector.

The object counts items. It does not store post text, titles, or account ids.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class CollectionStats:
    """Counts for a dry run or a live run."""

    source_type: str
    dry_run: bool
    sources: int = 0
    pages: int = 0
    fetched: int = 0
    written: int = 0
    would_write: int = 0
    duplicates: int = 0
    identical_text: int = 0
    skipped_empty: int = 0
    skipped_out_of_range: int = 0
    skipped_permission: int = 0
    errors: int = 0
    output_files: list[str] = field(default_factory=list)
    note: str = ""

    def to_dict(self) -> dict[str, object]:
        return {
            "source_type": self.source_type,
            "dry_run": self.dry_run,
            "sources": self.sources,
            "pages": self.pages,
            "fetched": self.fetched,
            "written": self.written,
            "would_write": self.would_write,
            "duplicates": self.duplicates,
            "identical_text": self.identical_text,
            "skipped_empty": self.skipped_empty,
            "skipped_out_of_range": self.skipped_out_of_range,
            "skipped_permission": self.skipped_permission,
            "errors": self.errors,
            "output_files": self.output_files,
            "note": self.note,
        }


def write_stats(stats: CollectionStats, log_dir: Path | None, stem: str) -> Path | None:
    """Write a statistics file under the log directory, which Git ignores."""
    if log_dir is None:
        return None
    log_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = log_dir / f"{stem}-{stamp}.json"
    path.write_text(json.dumps(stats.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    return path

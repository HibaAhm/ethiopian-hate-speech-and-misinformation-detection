"""Append-only raw storage for JSONL and CSV.

Existing record lines are never rewritten or truncated. A repeated run appends
only ids that are not already in the JSONL file. The resume cursor is a
separate state file and may be replaced; it does not contain post text.
"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ehsmd.collection.records import (
    CSV_COLUMNS,
    CollectionIntegrityError,
    CollectedRecord,
    source_slug,
)


@dataclass
class RawIndex:
    """Ids and text fingerprints already stored for one source."""

    record_ids: set[str]
    text_fingerprints: set[str]


class RawCollectionStore:
    """Append records for one source under a raw directory."""

    def __init__(self, directory: Path, source_key: str) -> None:
        self.directory = directory
        self.source_key = source_slug(source_key)
        self.jsonl_path = directory / f"{self.source_key}.jsonl"
        self.csv_path = directory / f"{self.source_key}.csv"
        self.state_path = directory / "_state" / f"{self.source_key}.json"

    def load_index(self) -> RawIndex:
        """Read ids already stored. A corrupt line stops the run without a rewrite."""
        record_ids: set[str] = set()
        fingerprints: set[str] = set()
        if not self.jsonl_path.is_file():
            return RawIndex(record_ids, fingerprints)
        with self.jsonl_path.open(encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                if not line.strip():
                    continue
                try:
                    item = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise CollectionIntegrityError(
                        f"Corrupt raw record in {self.jsonl_path} at line {line_number}. "
                        "The file was not modified."
                    ) from exc
                record_id = item.get("record_id")
                if not isinstance(record_id, str) or not record_id:
                    raise CollectionIntegrityError(
                        f"Raw record in {self.jsonl_path} at line {line_number} has no record_id."
                    )
                record_ids.add(record_id)
                fingerprint = item.get("metadata", {}).get("text_sha256")
                if isinstance(fingerprint, str):
                    fingerprints.add(fingerprint)
        return RawIndex(record_ids, fingerprints)

    def append(self, records: list[CollectedRecord]) -> int:
        """Append new records to the JSONL file and the CSV file.

        The JSONL file is the original. Its existing bytes are left in place.
        """
        if not records:
            return 0
        self.directory.mkdir(parents=True, exist_ok=True)
        already = self.load_index().record_ids
        fresh = [record for record in records if record.record_id not in already]
        if not fresh:
            return 0
        lines = [json.dumps(record.to_dict(), ensure_ascii=False) + "\n" for record in fresh]
        with self.jsonl_path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.writelines(lines)
            handle.flush()
        csv_has_rows = self.csv_path.is_file() and self.csv_path.stat().st_size > 0
        with self.csv_path.open("a", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
            if not csv_has_rows:
                writer.writeheader()
            for record in fresh:
                writer.writerow(record.to_csv_row())
            handle.flush()
        return len(fresh)

    def load_state(self) -> dict[str, Any]:
        """Return the resume cursor, or an empty mapping when this source is new."""
        if not self.state_path.is_file():
            return {}
        with self.state_path.open(encoding="utf-8") as handle:
            loaded = json.load(handle)
        if not isinstance(loaded, dict):
            raise CollectionIntegrityError(f"Resume state is not a JSON object: {self.state_path}")
        return loaded

    def save_state(self, state: dict[str, Any]) -> None:
        """Replace the resume cursor. This file is not a copy of the raw posts."""
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.state_path.with_suffix(".tmp")
        temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(self.state_path)

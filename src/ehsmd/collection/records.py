"""Shared records, identifiers, and the personal-data boundary."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from ehsmd import __version__

SOURCE_TYPES = ("telegram", "news", "social_media")
CONTENT_ROLES = ("message", "article", "comment")
CSV_COLUMNS = (
    "record_id",
    "source_type",
    "source_name",
    "source_url",
    "collected_at",
    "published_at",
    "language",
    "title",
    "text",
    "content_role",
    "parent_record_id",
    "native_id",
    "metadata_json",
)

# Keys that would store an account or a person. Channel titles use other names.
BLOCKED_METADATA_KEYS = {
    "access_hash",
    "api_hash",
    "api_id",
    "author",
    "author_id",
    "author_name",
    "email",
    "first_name",
    "from_id",
    "full_name",
    "ip",
    "ip_address",
    "last_name",
    "phone",
    "phone_number",
    "sender",
    "sender_id",
    "session",
    "user",
    "user_id",
    "user_name",
    "username",
}

_SLUG = re.compile(r"[^A-Za-z0-9._-]+")


class CollectionError(RuntimeError):
    """Raised when a collection run cannot continue safely."""


class CollectionIntegrityError(CollectionError):
    """Raised when an existing raw file cannot be read without rewriting it."""


def make_record_id(source_type: str, source_key: str, native_id: str) -> str:
    """Return a stable id for one source item.

    The id is a hash of the source type, the source key, and the platform's
    own item id. It does not contain the post text.
    """
    if source_type not in SOURCE_TYPES:
        raise ValueError(f"source_type must be one of: {', '.join(SOURCE_TYPES)}")
    if not str(source_key).strip() or not str(native_id).strip():
        raise ValueError("source_key and native_id must be non-empty")
    material = f"{source_type}\n{source_key}\n{native_id}".encode("utf-8")
    return hashlib.sha256(material).hexdigest()


def text_fingerprint(text: str) -> str:
    """Hash original text so repeat counts do not need a second copy of the text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def source_slug(value: str) -> str:
    """Return a single safe path segment for a raw file name."""
    slug = _SLUG.sub("-", value.strip()).strip(".-_").lower()
    if not slug or slug in {".", ".."}:
        raise ValueError("source key cannot be used as a file name")
    return slug[:80]


def utc_now() -> datetime:
    """Return the current time in UTC."""
    return datetime.now(timezone.utc)


def isoformat(value: datetime | None) -> str | None:
    """Serialize a datetime in UTC, or return None."""
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat()


def reject_personal_fields(payload: Any) -> None:
    """Raise when a mapping uses a blocked account or contact field name."""
    found = sorted(_blocked_paths(payload))
    if found:
        raise ValueError("Refusing to store personal identifiers: " + ", ".join(found))


def _blocked_paths(value: Any, prefix: str = "") -> list[str]:
    found: list[str] = []
    if isinstance(value, dict):
        for key, item in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            if str(key).lower() in BLOCKED_METADATA_KEYS:
                found.append(path)
            found.extend(_blocked_paths(item, path))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            found.extend(_blocked_paths(item, f"{prefix}[{index}]"))
    return found


@dataclass
class CollectedRecord:
    """One public text item stored in JSONL and CSV.

    ``text`` is the original text. Callers must not normalize it before
    constructing the record. ``language`` is taken from source configuration
    when the source is known; it is not guessed by the collector.
    """

    record_id: str
    source_type: str
    source_name: str
    source_url: str | None
    collected_at: str
    published_at: str | None
    language: str | None
    title: str | None
    text: str
    content_role: str
    parent_record_id: str | None
    native_id: str
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = {
            "record_id": self.record_id,
            "source_type": self.source_type,
            "source_name": self.source_name,
            "source_url": self.source_url,
            "collected_at": self.collected_at,
            "published_at": self.published_at,
            "language": self.language,
            "title": self.title,
            "text": self.text,
            "content_role": self.content_role,
            "parent_record_id": self.parent_record_id,
            "native_id": self.native_id,
            "metadata": {
                "schema_version": 1,
                "tool_version": __version__,
                **self.metadata,
            },
        }
        reject_personal_fields(payload)
        return payload

    def to_csv_row(self) -> dict[str, str]:
        import json

        payload = self.to_dict()
        row: dict[str, str] = {}
        for column in CSV_COLUMNS:
            if column == "metadata_json":
                row[column] = json.dumps(payload["metadata"], ensure_ascii=False, sort_keys=True)
            else:
                value = payload[column]
                row[column] = "" if value is None else str(value)
        return row

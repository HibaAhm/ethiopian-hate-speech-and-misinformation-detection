"""Collect public Telegram channel messages listed as approved.

The registry is ``data/source_registry/telegram_sources.csv``. A row is
collected only when ``approval_status`` is ``approved``. This test mode stores
at most 20 messages per channel. It does not read private groups, and it does
not write into the benchmark files under ``data/raw/huggingface``.

Credentials are read from the environment after ``.env`` is loaded. They are
never included in logs or error text.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Protocol

from dotenv import load_dotenv

from ehsmd.collection.retry import RetryPolicy, RetryableError, retry_call
from ehsmd.collection.telegram import (
    TelegramConfigError,
    TelegramPermissionError,
    assert_public_broadcast,
    validate_public_channel_username,
)
from ehsmd.config import project_root

TEST_MODE_LIMIT = 20
REGISTRY_FIELDS = ("channel_username", "language", "approval_status", "notes")
ALLOWED_LANGUAGES = {"", "am", "om", "en", "mixed", "unknown"}
_SECRET_ENV_NAMES = ("TELEGRAM_API_ID", "TELEGRAM_API_HASH")


class TelegramCollectorError(TelegramConfigError):
    """Raised when the registry collector cannot start or continue safely."""


@dataclass(frozen=True)
class ApprovedChannel:
    """One public channel row from the source registry."""

    channel_username: str
    language: str
    notes: str
    approval_status: str = "approved"


@dataclass(frozen=True)
class ChannelFacts:
    """Public facts needed before any message is stored."""

    username: str
    title: str
    entity_type: str
    broadcast: bool
    megagroup: bool


@dataclass(frozen=True)
class PublicMessage:
    """One public channel post. No sender identity is included."""

    message_id: int
    text: str
    message_date: datetime


class PublicChannelReader(Protocol):
    """The small surface the collector needs from Telethon."""

    def describe_channel(self, username: str) -> ChannelFacts:
        """Return public channel facts or refuse a group or private chat."""

    def iter_messages(self, username: str) -> Iterable[PublicMessage]:
        """Yield messages, newest first."""

    def close(self) -> None:
        """Release the network client."""


def collect_approved_channels(
    root: Path | None = None,
    *,
    reader: PublicChannelReader | None = None,
    max_messages: int = TEST_MODE_LIMIT,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    channel: str | None = None,
    dry_run: bool = False,
    environ: dict[str, str] | None = None,
) -> dict[str, object]:
    """Append new public messages for approved registry rows.

    ``channel`` limits the run to one registry username. That row must already
    be approved. A pending or missing username stops the run before Telegram
    is contacted. ``dry_run`` reports the selected channels and does not
    download messages. ``reader`` is injected by tests.
    """
    root = root or project_root()
    limit = _test_mode_limit(max_messages)
    channels = channels_for_run(root / "data" / "source_registry" / "telegram_sources.csv", channel)
    if dry_run:
        return {
            "dry_run": True,
            "channels": [item.channel_username for item in channels],
            "max_messages": limit,
            "written": 0,
            "output_files": [
                f"data/raw/telegram/{item.channel_username.lower()}.jsonl" for item in channels
            ],
        }
    owns_reader = reader is None
    if reader is None:
        _require_credentials(environ)
        reader = TelethonPublicReader.from_environment(root, environ)
    counts: dict[str, object] = {
        "dry_run": False,
        "channels": 0,
        "written": 0,
        "duplicates": 0,
        "skipped_empty": 0,
        "skipped_date": 0,
    }
    try:
        for selected in channels:
            written, duplicates, empty, dated = _collect_channel(
                root,
                reader,
                selected,
                limit=limit,
                start_date=start_date,
                end_date=end_date,
            )
            counts["channels"] += 1
            counts["written"] += written
            counts["duplicates"] += duplicates
            counts["skipped_empty"] += empty
            counts["skipped_date"] += dated
    finally:
        if owns_reader:
            reader.close()
    return counts


def load_approved_channels(path: Path) -> list[ApprovedChannel]:
    """Return approved public channels. Other statuses are ignored."""
    return [row for row in _load_registry(path) if row.approval_status == "approved"]


def channels_for_run(path: Path, channel: str | None) -> list[ApprovedChannel]:
    """Choose the approved rows for this run without opening Telegram.

    No username collects every approved row. A username must be present and
    approved. Pending and missing names raise before any network call.
    """
    rows = _load_registry(path)
    if channel is None:
        approved = [row for row in rows if row.approval_status == "approved"]
        if not approved:
            raise TelegramCollectorError(
                "No approved Telegram channels are in data/source_registry/telegram_sources.csv. "
                "No messages were collected."
            )
        return approved
    requested = validate_public_channel_username(channel)
    match = next((row for row in rows if row.channel_username.lower() == requested.lower()), None)
    if match is None:
        raise TelegramCollectorError(
            f"{requested} is not in data/source_registry/telegram_sources.csv. No messages were collected."
        )
    if match.approval_status != "approved":
        raise TelegramCollectorError(
            f"{requested} has approval_status {match.approval_status}, not approved. "
            "No messages were collected."
        )
    return [match]


def _load_registry(path: Path) -> list[ApprovedChannel]:
    """Read every registry row, including rows that are not approved."""
    if not path.is_file():
        raise TelegramCollectorError(f"Telegram source registry is missing: {path.as_posix()}")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or tuple(name.strip() for name in reader.fieldnames) != REGISTRY_FIELDS:
            raise TelegramCollectorError(
                "telegram_sources.csv must have columns "
                "channel_username, language, approval_status, notes."
            )
        loaded: list[ApprovedChannel] = []
        for line_number, row in enumerate(reader, start=2):
            username_raw = (row.get("channel_username") or "").strip()
            if not username_raw:
                continue
            username = validate_public_channel_username(username_raw)
            language = (row.get("language") or "").strip().casefold()
            if language not in ALLOWED_LANGUAGES:
                raise TelegramCollectorError(
                    f"Row {line_number} has language {language!r}. "
                    "Use am, om, en, mixed, unknown, or leave it empty."
                )
            status = (row.get("approval_status") or "").strip().casefold()
            loaded.append(
                ApprovedChannel(
                    channel_username=username,
                    language=language,
                    notes=(row.get("notes") or "").strip(),
                    approval_status=status,
                )
            )
    return loaded


def _collect_channel(
    root: Path,
    reader: PublicChannelReader,
    channel: ApprovedChannel,
    *,
    limit: int,
    start_date: datetime | None,
    end_date: datetime | None,
) -> tuple[int, int, int, int]:
    facts = reader.describe_channel(channel.channel_username)
    public_username = assert_public_broadcast(
        entity_type=facts.entity_type,
        username=facts.username,
        broadcast=facts.broadcast,
        megagroup=facts.megagroup,
    )
    destination = root / "data" / "raw" / "telegram" / f"{public_username.lower()}.jsonl"
    _refuse_benchmark_path(root, destination)
    seen = _load_message_ids(destination)
    room = limit - len(seen)
    if room <= 0:
        return 0, 0, 0, 0
    written = duplicates = empty = dated = 0
    scanned = 0
    scan_cap = max(limit * 10, limit)
    collected_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("a", encoding="utf-8", newline="\n") as handle:
        for message in reader.iter_messages(public_username):
            scanned += 1
            if scanned > scan_cap:
                break
            published = _as_utc(message.message_date)
            if start_date is not None and published < start_date:
                dated += 1
                break
            if end_date is not None and published > end_date:
                dated += 1
                continue
            if written >= room:
                break
            text = message.text.strip()
            if not text:
                empty += 1
                continue
            if message.message_id in seen:
                duplicates += 1
                continue
            record = {
                "message_id": message.message_id,
                "channel_name": facts.title or public_username,
                "channel_username": public_username,
                "text": message.text,
                "message_date": published.isoformat(),
                "message_url": f"https://t.me/{public_username}/{message.message_id}",
                "collection_date": collected_at,
                "language": channel.language,
            }
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            seen.add(message.message_id)
            written += 1
    return written, duplicates, empty, dated


def _load_message_ids(path: Path) -> set[int]:
    found: set[int] = set()
    if not path.is_file():
        return found
    with path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise TelegramCollectorError(
                    f"Refusing to append to a damaged Telegram file at line {line_number}: {path.as_posix()}"
                ) from exc
            message_id = item.get("message_id")
            if isinstance(message_id, int):
                found.add(message_id)
    return found


def _refuse_benchmark_path(root: Path, destination: Path) -> None:
    benchmark = (root / "data" / "raw" / "huggingface").resolve()
    if benchmark in destination.resolve().parents or destination.resolve() == benchmark:
        raise TelegramCollectorError("Refusing to write Telegram output into the benchmark dataset folder.")


def _test_mode_limit(max_messages: int) -> int:
    if not isinstance(max_messages, int) or isinstance(max_messages, bool) or max_messages < 1:
        raise TelegramCollectorError("max_messages must be a positive integer.")
    if max_messages > TEST_MODE_LIMIT:
        raise TelegramCollectorError(
            f"Test mode collects at most {TEST_MODE_LIMIT} messages per approved channel."
        )
    return max_messages


def _require_credentials(environ: dict[str, str] | None) -> None:
    env = os.environ if environ is None else environ
    missing = [name for name in _SECRET_ENV_NAMES if not env.get(name, "").strip()]
    if missing:
        raise TelegramCollectorError(
            "Telegram credentials are missing. Fill TELEGRAM_API_ID and TELEGRAM_API_HASH in .env. "
            "The values are not shown."
        )
    try:
        int(env["TELEGRAM_API_ID"].strip())
    except ValueError as exc:
        raise TelegramCollectorError("TELEGRAM_API_ID must be an integer. The value is not shown.") from exc


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _parse_cli_date(value: str | None, *, end_of_day: bool) -> datetime | None:
    if value is None:
        return None
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError as exc:
        raise TelegramCollectorError("Dates must use YYYY-MM-DD.") from exc
    if end_of_day:
        return parsed.replace(hour=23, minute=59, second=59)
    return parsed


class TelethonPublicReader:
    """Telethon adapter that reads one public broadcast channel at a time."""

    def __init__(self, client: object, *, policy: RetryPolicy, sleep) -> None:
        self._client = client
        self._policy = policy
        self._sleep = sleep
        self._entities: dict[str, object] = {}

    @classmethod
    def from_environment(cls, root: Path, environ: dict[str, str] | None = None) -> TelethonPublicReader:
        import time

        env = os.environ if environ is None else environ
        api_id = int(env["TELEGRAM_API_ID"].strip())
        api_hash = env["TELEGRAM_API_HASH"].strip()
        try:
            from telethon.sync import TelegramClient
        except ImportError as exc:
            raise TelegramCollectorError(
                "Telethon is not installed. Run pip install -r requirements.txt before a live collection."
            ) from exc
        session_name = env.get("TELEGRAM_SESSION_NAME", "").strip() or "ehsmd_research"
        session_dir = root / "sessions"
        session_dir.mkdir(parents=True, exist_ok=True)
        client = TelegramClient(str(session_dir / session_name), api_id, api_hash)
        client.connect()
        if not client.is_user_authorized():
            client.disconnect()
            raise TelegramCollectorError(
                "Telegram session is not authorized. Run "
                "`python -m ehsmd.collection telegram --login` once. That command does not collect messages."
            )
        policy = RetryPolicy(
            max_attempts=4,
            base_delay_seconds=1,
            max_delay_seconds=60,
            max_flood_wait_seconds=900,
        )
        return cls(client, policy=policy, sleep=time.sleep)

    def close(self) -> None:
        disconnect = getattr(self._client, "disconnect", None)
        if callable(disconnect):
            disconnect()

    def describe_channel(self, username: str) -> ChannelFacts:
        entity = self._call(lambda: self._client.get_entity(username))
        self._entities[username.lower()] = entity
        class_name = type(entity).__name__
        if class_name == "User":
            entity_type, broadcast, megagroup, public_username, title = "user", False, False, None, ""
        elif class_name == "Chat":
            entity_type, broadcast, megagroup = "chat", False, False
            public_username, title = getattr(entity, "username", None), getattr(entity, "title", "") or ""
        elif class_name == "Channel":
            entity_type = "channel"
            broadcast = bool(getattr(entity, "broadcast", False))
            megagroup = bool(getattr(entity, "megagroup", False))
            public_username = getattr(entity, "username", None)
            title = getattr(entity, "title", "") or ""
        else:
            raise TelegramPermissionError("Unrecognized Telegram entity. Refusing to collect.")
        checked = assert_public_broadcast(
            entity_type=entity_type,
            username=public_username,
            broadcast=broadcast,
            megagroup=megagroup,
        )
        return ChannelFacts(
            username=checked,
            title=title or checked,
            entity_type=entity_type,
            broadcast=broadcast,
            megagroup=megagroup,
        )

    def iter_messages(self, username: str) -> Iterable[PublicMessage]:
        entity = self._entities.get(username.lower())
        if entity is None:
            self.describe_channel(username)
            entity = self._entities[username.lower()]

        def operation():
            return list(self._client.get_messages(entity, limit=TEST_MODE_LIMIT * 10))

        for message in self._call(operation):
            message_id = getattr(message, "id", None)
            published = getattr(message, "date", None)
            if not isinstance(message_id, int) or published is None:
                continue
            if getattr(message, "action", None) is not None:
                text = ""
            else:
                text = getattr(message, "message", None) or ""
            yield PublicMessage(message_id=message_id, text=text, message_date=published)

    def _call(self, operation):
        try:
            from telethon.errors import (
                ChannelPrivateError,
                FloodWaitError,
                UsernameInvalidError,
                UsernameNotOccupiedError,
            )
        except ImportError:
            return retry_call(operation, policy=self._policy, sleep=self._sleep)

        def wrapped():
            try:
                return operation()
            except FloodWaitError as exc:
                raise RetryableError("Telegram rate limit.", seconds=getattr(exc, "seconds", None)) from exc
            except (TimeoutError, ConnectionError, OSError) as exc:
                raise RetryableError("Temporary Telegram network failure.") from exc
            except (ChannelPrivateError, UsernameInvalidError, UsernameNotOccupiedError) as exc:
                raise TelegramPermissionError(
                    "Telegram refused this username or the chat is private. No messages were stored."
                ) from exc

        return retry_call(wrapped, policy=self._policy, sleep=self._sleep)


def main(argv: list[str] | None = None) -> int:
    """Load ``.env`` and collect, or stop when the registry has no approval."""
    parser = argparse.ArgumentParser(
        description="Collect at most 20 public messages from each approved Telegram channel."
    )
    parser.add_argument("--max-messages", type=int, default=TEST_MODE_LIMIT)
    parser.add_argument("--channel", default=None, help="Collect one registry username. It must be approved.")
    parser.add_argument("--dry-run", action="store_true", help="Report the selected channels and do not download messages.")
    parser.add_argument("--start-date", default=None, help="UTC start date YYYY-MM-DD.")
    parser.add_argument("--end-date", default=None, help="UTC end date YYYY-MM-DD.")
    args = parser.parse_args(argv)
    root = project_root()
    load_dotenv(root / ".env")
    try:
        counts = collect_approved_channels(
            root,
            max_messages=args.max_messages,
            start_date=_parse_cli_date(args.start_date, end_of_day=False),
            end_date=_parse_cli_date(args.end_date, end_of_day=True),
            channel=args.channel,
            dry_run=args.dry_run,
        )
    except (TelegramCollectorError, TelegramPermissionError) as exc:
        print(json.dumps({"ok": False, "error": _public_error(str(exc))}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps({"ok": True, **counts}, ensure_ascii=False))
    return 0


def _public_error(message: str) -> str:
    """Drop credential values if a library message echoed the environment."""
    redacted = message
    for name in _SECRET_ENV_NAMES:
        value = os.environ.get(name, "").strip()
        if value:
            redacted = redacted.replace(value, "[redacted]")
    return redacted


if __name__ == "__main__":
    sys.exit(main())

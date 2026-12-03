"""Telethon adapter for public broadcast channels.

This module imports Telethon only when a live client is constructed. It reads
channel messages. It does not download media, list members, or join chats.
"""

from __future__ import annotations

import os
from datetime import timezone

from ehsmd.collection.retry import RetryPolicy, retry_call
from ehsmd.collection.settings import CollectionSettings
from ehsmd.collection.telegram import TelegramConfigError, TelegramPermissionError
from ehsmd.collection.telegram_collect import ChannelDescription, TelegramMessage


class TelethonChannelSource:
    """Read public channel history through a Telethon session."""

    def __init__(self, client: object, *, policy: RetryPolicy, sleep) -> None:
        self._client = client
        self._policy = policy
        self._sleep = sleep
        self._entities: dict[str, object] = {}

    @classmethod
    def from_environment(
        cls,
        settings: CollectionSettings,
        environ: dict[str, str] | None = None,
    ) -> TelethonChannelSource:
        """Open a session using credentials already accepted by ``assert_telegram_ready``."""
        import time

        env = os.environ if environ is None else environ
        api_id_raw = env.get("TELEGRAM_API_ID", "").strip()
        api_hash = env.get("TELEGRAM_API_HASH", "").strip()
        try:
            api_id = int(api_id_raw)
        except ValueError as exc:
            raise TelegramConfigError("TELEGRAM_API_ID must be an integer.") from exc
        try:
            from telethon.sync import TelegramClient
        except ImportError as exc:
            raise TelegramConfigError(
                "Telethon is not installed. Install requirements.txt before a live Telegram run."
            ) from exc
        session_name = env.get("TELEGRAM_SESSION_NAME", "").strip() or "ehsmd_research"
        settings.session_dir.mkdir(parents=True, exist_ok=True)
        client = TelegramClient(str(settings.session_dir / session_name), api_id, api_hash)
        client.connect()
        if not client.is_user_authorized():
            client.disconnect()
            raise TelegramConfigError(
                "Telegram session is not authorized. Run "
                "`python -m ehsmd.collection telegram --login` once, then collect. "
                "Do not commit the session file."
            )
        source = cls(client, policy=settings.retry, sleep=time.sleep)
        return source

    def close(self) -> None:
        disconnect = getattr(self._client, "disconnect", None)
        if disconnect is not None:
            disconnect()

    def describe_channel(self, username: str) -> ChannelDescription:
        entity = self._call(lambda: self._client.get_entity(username))
        self._entities[username.lower()] = entity
        kind, broadcast, megagroup, public_username, title = _entity_facts(entity)
        if kind != "channel" or megagroup or not broadcast or not public_username:
            raise TelegramPermissionError(
                "Refusing a group, private channel, or user account before reading messages."
            )
        return ChannelDescription(
            username=public_username,
            title=title or public_username,
            entity_type=kind,
            broadcast=broadcast,
            megagroup=megagroup,
        )

    def fetch_messages(self, username: str, *, page_size: int, min_id: int) -> list[TelegramMessage]:
        entity = self._entities.get(username.lower())
        if entity is None:
            self.describe_channel(username)
            entity = self._entities[username.lower()]

        def operation() -> list[object]:
            messages = self._client.get_messages(
                entity,
                limit=page_size,
                min_id=min_id,
                reverse=True,
            )
            return list(messages)

        batch = self._call(operation)
        items: list[TelegramMessage] = []
        for message in batch:
            message_id = getattr(message, "id", None)
            if not isinstance(message_id, int):
                continue
            published = getattr(message, "date", None)
            if published is None:
                continue
            if published.tzinfo is None:
                published = published.replace(tzinfo=timezone.utc)
            text = getattr(message, "message", None) or ""
            if getattr(message, "action", None) is not None:
                text = ""
            items.append(
                TelegramMessage(
                    message_id=message_id,
                    text=text,
                    published_at=published,
                    views=getattr(message, "views", None),
                    has_media=getattr(message, "media", None) is not None,
                )
            )
        return items

    def _call(self, operation):
        try:
            from telethon.errors import (
                ChannelPrivateError,
                FloodWaitError,
                UsernameInvalidError,
                UsernameNotOccupiedError,
            )
        except ImportError:
            return operation()

        def wrapped():
            try:
                return operation()
            except FloodWaitError as exc:
                raise _FloodWait(getattr(exc, "seconds", None)) from exc
            except (ChannelPrivateError, UsernameInvalidError, UsernameNotOccupiedError) as exc:
                raise TelegramPermissionError(
                    "Telegram refused this username or the chat is private. No messages were stored."
                ) from exc

        return retry_call(wrapped, policy=self._policy, sleep=self._sleep)


class _FloodWait(Exception):
    """Local carrier for Telethon's wait hint so retry logic can see ``seconds``."""

    def __init__(self, seconds: object) -> None:
        super().__init__("Telegram rate limit.")
        self.seconds = seconds


def _visible_password() -> str:
    """Read the Telegram cloud password with a normal prompt.

    Cursor's terminal does not accept Telethon's hidden password prompt.
    The characters are visible. The value is not printed again and is not written to ``.env``.
    """
    return input("Please enter your password. It will be visible. Press Enter when done: ")


def authorize_session(settings: CollectionSettings, environ: dict[str, str] | None = None) -> None:
    """Run Telethon's login flow and disconnect without reading messages."""
    env = os.environ if environ is None else environ
    api_id_raw = env.get("TELEGRAM_API_ID", "").strip()
    api_hash = env.get("TELEGRAM_API_HASH", "").strip()
    if not api_id_raw or not api_hash:
        raise TelegramConfigError(
            "Telegram credentials are missing. Copy .env.example to .env and fill in "
            "TELEGRAM_API_ID and TELEGRAM_API_HASH."
        )
    try:
        api_id = int(api_id_raw)
    except ValueError as exc:
        raise TelegramConfigError("TELEGRAM_API_ID must be an integer.") from exc
    try:
        from telethon.sync import TelegramClient
    except ImportError as exc:
        raise TelegramConfigError(
            "Telethon is not installed. Install requirements.txt before authorizing a session."
        ) from exc
    session_name = env.get("TELEGRAM_SESSION_NAME", "").strip() or "ehsmd_research"
    settings.session_dir.mkdir(parents=True, exist_ok=True)
    client = TelegramClient(str(settings.session_dir / session_name), api_id, api_hash)
    try:
        client.start(password=_visible_password)
    finally:
        client.disconnect()


def _entity_facts(entity: object) -> tuple[str, bool, bool, str | None, str]:
    class_name = type(entity).__name__
    if class_name == "User":
        return "user", False, False, None, ""
    if class_name == "Chat":
        return "chat", False, False, getattr(entity, "username", None), getattr(entity, "title", "") or ""
    if class_name == "Channel":
        return (
            "channel",
            bool(getattr(entity, "broadcast", False)),
            bool(getattr(entity, "megagroup", False)),
            getattr(entity, "username", None),
            getattr(entity, "title", "") or "",
        )
    raise TelegramPermissionError("Unrecognized Telegram entity. Refusing to collect.")

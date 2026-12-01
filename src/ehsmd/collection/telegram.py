"""Guards for Telethon collection.

Network calls live in ``telethon_client.py`` and start only after these checks
pass. Private channels, groups, invite links, and user accounts are refused.
"""

from __future__ import annotations

import os
import re

_PUBLIC_USERNAME = re.compile(r"^[A-Za-z][A-Za-z0-9_]{3,31}$")


class TelegramConfigError(RuntimeError):
    """Raised when Telegram collection is not allowed to start."""


class TelegramPermissionError(TelegramConfigError):
    """Raised when a chat is outside the public-channel boundary."""


def assert_telegram_ready(allowlist: list[str], environ: dict[str, str] | None = None) -> None:
    """Check credentials and the public-channel allowlist.

    The allowlist must name the channels the group is permitted to read.
    An empty allowlist is treated as "no collection approved", even when
    credentials are present.
    """
    env = os.environ if environ is None else environ
    api_id = env.get("TELEGRAM_API_ID", "").strip()
    api_hash = env.get("TELEGRAM_API_HASH", "").strip()
    if not api_id or not api_hash:
        raise TelegramConfigError(
            "Telegram credentials are missing. Copy .env.example to .env and fill in TELEGRAM_API_ID and TELEGRAM_API_HASH."
        )
    if not allowlist:
        raise TelegramConfigError(
            "Refusing to collect: configs/config.yaml has an empty telegram_allowlist."
        )


def validate_public_channel_username(value: str) -> str:
    """Return a public channel username or refuse an invite or private link.

    The result keeps the caller's spelling. Callers compare allowlist entries
    case-insensitively.
    """
    username = value.strip()
    if username.startswith("@"):
        username = username[1:]
    lowered = username.lower()
    if (
        not username
        or "/" in username
        or "+" in username
        or " " in username
        or "t.me" in lowered
        or "joinchat" in lowered
        or lowered.startswith("http")
    ):
        raise TelegramPermissionError(
            "Refusing a Telegram target that is not a public channel username. "
            "Invite links, private channels, and groups are not collected."
        )
    if not _PUBLIC_USERNAME.match(username):
        raise TelegramPermissionError(
            "Telegram channel username must be a public handle of 4 to 32 characters."
        )
    return username


def assert_public_broadcast(
    *,
    entity_type: str,
    username: str | None,
    broadcast: bool,
    megagroup: bool,
) -> str:
    """Return the public username when the entity is a broadcast channel.

    ``entity_type`` is ``channel``, ``chat``, or ``user`` as reported by Telethon.
    Groups and user accounts are refused before any message is read.
    """
    if entity_type == "user":
        raise TelegramPermissionError("Refusing to collect a Telegram user account.")
    if entity_type != "channel" or megagroup or not broadcast:
        raise TelegramPermissionError(
            "Refusing a group or private chat. Only public broadcast channels are collected."
        )
    if not username:
        raise TelegramPermissionError("Refusing a channel that has no public username.")
    return validate_public_channel_username(username)

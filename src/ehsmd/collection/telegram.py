"""Guards for future Telethon collection.

The Telethon client is not started here. A later phase may import Telethon
only after ``assert_telegram_ready`` succeeds and the ethics checklist is done.
"""

from __future__ import annotations

import os


class TelegramConfigError(RuntimeError):
    """Raised when Telegram collection is not allowed to start."""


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

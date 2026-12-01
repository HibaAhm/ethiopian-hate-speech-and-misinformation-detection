"""Collection interfaces.

Telegram, news, and social collectors refuse to run without an allowlist.
Live network clients are constructed only by the command line or by an
explicit official-API registration. Tests inject synthetic sources instead.
"""

from ehsmd.collection.telegram import (
    TelegramConfigError,
    TelegramPermissionError,
    assert_public_broadcast,
    assert_telegram_ready,
    validate_public_channel_username,
)
from ehsmd.collection.web import WebCollectionError, assert_web_source_allowed

__all__ = [
    "TelegramConfigError",
    "TelegramPermissionError",
    "WebCollectionError",
    "assert_public_broadcast",
    "assert_telegram_ready",
    "assert_web_source_allowed",
    "validate_public_channel_username",
]

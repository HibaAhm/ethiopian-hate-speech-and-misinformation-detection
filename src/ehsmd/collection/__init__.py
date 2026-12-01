"""Collection interfaces.

Network collection is a later phase. These checks stop a scraper or Telegram
client from running without an allowlist and credentials.
"""

from ehsmd.collection.telegram import (
    TelegramConfigError,
    assert_telegram_ready,
)
from ehsmd.collection.web import WebCollectionError, assert_web_source_allowed

__all__ = [
    "TelegramConfigError",
    "WebCollectionError",
    "assert_telegram_ready",
    "assert_web_source_allowed",
]

"""Retry and rate-limit waits.

The sleep function is injected so tests can record waits without pausing.
A server wait longer than ``max_flood_wait_seconds`` stops the run. The caller
keeps the last saved resume cursor and tries again later.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from ehsmd.collection.records import CollectionError


class RetryableError(Exception):
    """A temporary failure. ``seconds`` is an explicit wait when the server sent one."""

    def __init__(self, message: str, seconds: float | None = None) -> None:
        super().__init__(message)
        self.seconds = seconds


class RateLimitStop(CollectionError):
    """Raised when a rate limit cannot be waited out in this run."""


@dataclass(frozen=True)
class RetryPolicy:
    """Bounds for repeated attempts."""

    max_attempts: int
    base_delay_seconds: float
    max_delay_seconds: float
    max_flood_wait_seconds: float


def retry_call(
    operation: Callable[[], object],
    *,
    policy: RetryPolicy,
    sleep: Callable[[float], None],
    on_retry: Callable[[BaseException, float, int], None] | None = None,
) -> object:
    """Call ``operation`` until it returns or the retry policy is exhausted."""
    if policy.max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")
    attempt = 0
    while True:
        try:
            return operation()
        except (KeyboardInterrupt, SystemExit):
            raise
        except RateLimitStop:
            raise
        except Exception as exc:
            if not _is_retryable(exc):
                raise
            delay = _delay_for(exc, attempt, policy)
            if on_retry is not None:
                on_retry(exc, delay, attempt)
            sleep(delay)
            attempt += 1


def _is_retryable(exc: BaseException) -> bool:
    if isinstance(exc, RetryableError):
        return True
    seconds = getattr(exc, "seconds", None)
    return isinstance(seconds, (int, float)) and not isinstance(seconds, bool)


def _delay_for(exc: BaseException, attempt: int, policy: RetryPolicy) -> float:
    if attempt + 1 >= policy.max_attempts:
        raise RateLimitStop("Stopped after the configured retry attempts.") from exc
    hinted = getattr(exc, "seconds", None)
    if isinstance(hinted, (int, float)) and not isinstance(hinted, bool):
        if hinted < 0:
            raise RateLimitStop("Rate limit returned a negative wait.") from exc
        if hinted > policy.max_flood_wait_seconds:
            raise RateLimitStop(
                "Rate limit asked for "
                f"{hinted} seconds, which is above max_flood_wait_seconds. Resume the run later."
            ) from exc
        return float(hinted)
    delay = policy.base_delay_seconds * (2**attempt)
    return min(delay, policy.max_delay_seconds)

"""Guards for future web collection with BeautifulSoup or Scrapy.

Fetching is not implemented. The allowlist and URL checks define the boundary
a later crawler has to respect, including robots.txt.
"""

from __future__ import annotations

from urllib.parse import urlparse


class WebCollectionError(RuntimeError):
    """Raised when a URL is outside the approved collection boundary."""


def assert_web_source_allowed(url: str, allowed_domains: list[str]) -> str:
    """Return the hostname when ``url`` is on an approved domain.

    Only ``http`` and ``https`` URLs are accepted. An empty allowlist refuses
    every URL so collection cannot start by accident.
    """
    if not allowed_domains:
        raise WebCollectionError("Refusing to collect: the web domain allowlist is empty.")

    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise WebCollectionError("Only absolute http(s) URLs can be collected.")

    hostname = parsed.hostname.lower()
    approved = {domain.lower().strip() for domain in allowed_domains}
    if hostname not in approved:
        raise WebCollectionError(f"{hostname} is not on the web domain allowlist.")
    return hostname

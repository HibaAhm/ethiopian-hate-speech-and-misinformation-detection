"""HTTP fetch for permitted news pages.

Redirects that leave the allowlist are refused. robots.txt is checked for the
configured user agent. The client does not imitate a browser and does not solve
challenges.
"""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import httpx

from ehsmd.collection.records import CollectionError
from ehsmd.collection.retry import RetryPolicy, RetryableError, retry_call
from ehsmd.collection.web import assert_web_source_allowed


@dataclass
class FetchResult:
    """One completed HTTP response after allowlist and robots checks."""

    url: str
    final_url: str
    status_code: int
    text: str


class HttpxNewsFetcher:
    """Fetch public pages with httpx."""

    def __init__(
        self,
        *,
        allowlist: list[str],
        user_agent: str,
        policy: RetryPolicy,
        max_bytes: int,
        timeout_seconds: float = 30.0,
        sleep=None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        import time

        self.allowlist = allowlist
        self.user_agent = user_agent
        self.policy = policy
        self.max_bytes = max_bytes
        self.sleep = sleep or time.sleep
        self._robots: dict[str, str] = {}
        self._client = httpx.Client(
            headers={"User-Agent": user_agent},
            timeout=timeout_seconds,
            follow_redirects=False,
            transport=transport,
        )

    def close(self) -> None:
        self._client.close()

    def fetch(self, url: str) -> FetchResult:
        """Return the page body when the URL stays on an allowed host."""
        current = url
        for _ in range(5):
            assert_web_source_allowed(current, self.allowlist)
            if not self._robots_allowed(current):
                raise CollectionError(f"robots.txt disallows {current}")
            response = self._send(current)
            if response.status_code in {301, 302, 303, 307, 308}:
                location = response.headers.get("location")
                if not location:
                    raise CollectionError(f"Redirect from {current} has no location.")
                current = urljoin(current, location)
                continue
            if response.status_code >= 400:
                raise CollectionError(f"HTTP {response.status_code} for {current}")
            text = response.text
            if len(text.encode("utf-8")) > self.max_bytes:
                raise CollectionError(f"Response from {current} exceeds max_response_bytes.")
            return FetchResult(
                url=url,
                final_url=str(response.url),
                status_code=response.status_code,
                text=text,
            )
        raise CollectionError(f"Too many redirects starting at {url}")

    def _robots_allowed(self, url: str) -> bool:
        parsed = urlparse(url)
        robots_url = f"{parsed.scheme}://{parsed.hostname}/robots.txt"
        if robots_url not in self._robots:
            try:
                response = self._send(robots_url)
            except (CollectionError, httpx.HTTPError):
                return False
            self._robots[robots_url] = response.text if response.status_code == 200 else ""
        parser = RobotFileParser()
        parser.parse(self._robots[robots_url].splitlines())
        return parser.can_fetch(self.user_agent, url)

    def _send(self, url: str) -> httpx.Response:
        def operation() -> httpx.Response:
            try:
                response = self._client.get(url)
            except httpx.TimeoutException as exc:
                raise RetryableError(f"Timeout for {url}") from exc
            except httpx.TransportError as exc:
                raise RetryableError(f"Transport error for {url}") from exc
            if response.status_code in {429, 503}:
                hinted = _retry_after(response)
                raise RetryableError(f"HTTP {response.status_code} for {url}", seconds=hinted)
            return response

        sent = retry_call(operation, policy=self.policy, sleep=self.sleep)
        if not isinstance(sent, httpx.Response):
            raise CollectionError(f"Unexpected fetch result for {url}")
        return sent


def _retry_after(response: httpx.Response) -> float | None:
    value = response.headers.get("retry-after")
    if value is None:
        return None
    try:
        return float(value)
    except ValueError:
        return None

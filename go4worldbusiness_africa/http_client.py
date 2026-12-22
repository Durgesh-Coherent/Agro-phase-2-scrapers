"""Plain HTTP fetching for go4worldbusiness.com (no browser needed)."""

from __future__ import annotations

import logging
import random
import threading
import time

import httpx

import config

logger = logging.getLogger(__name__)


class FetchError(RuntimeError):
    pass


def _looks_blocked(html: str) -> bool:
    lower = html.lower()
    if len(html) < 2000:
        return True
    if "just a moment" in lower and "cloudflare" in lower:
        return True
    if "verifying you are human" in lower or "performing security verification" in lower:
        return True
    return False


def _is_waf_challenge(html: str) -> bool:
    lower = html.lower()
    return "awswafcookiedomainlist" in lower or "human verification" in lower


_block_lock = threading.Lock()
_blocked_until = 0.0


def _wait_out_any_active_block() -> None:
    with _block_lock:
        remaining = _blocked_until - time.time()
    if remaining > 0:
        logger.warning("Waiting %.0fs for shared WAF cool-down to clear", remaining)
        time.sleep(remaining)


def _trigger_waf_backoff() -> None:
    global _blocked_until
    with _block_lock:
        _blocked_until = max(_blocked_until, time.time() + config.WAF_BACKOFF_SECONDS)
    logger.warning(
        "WAF challenge detected — pausing all workers for %.0fs", config.WAF_BACKOFF_SECONDS
    )


class G4WClient:
    """Thread-safe-ish plain HTTP client. Create one per worker thread."""

    def __init__(self) -> None:
        self._client = httpx.Client(
            timeout=config.REQUEST_TIMEOUT,
            follow_redirects=True,
            headers={
                "User-Agent": config.USER_AGENT,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
                "Referer": config.BASE_URL + "/",
            },
        )

    def close(self) -> None:
        self._client.close()

    def get(self, url: str) -> str:
        last_exc: Exception | None = None
        for attempt in range(1, config.MAX_RETRIES + 1):
            _wait_out_any_active_block()
            time.sleep(random.uniform(config.MIN_DELAY_SECONDS, config.MAX_DELAY_SECONDS))
            try:
                response = self._client.get(url)
                html = response.text or ""
                if _is_waf_challenge(html):
                    _trigger_waf_backoff()
                    raise FetchError(f"WAF challenge for {url}")
                is_no_result_page = (
                    response.status_code == 404
                    and "shownoresultmsg" in str(response.url).lower()
                )
                if response.status_code >= 400 and not is_no_result_page:
                    raise FetchError(f"HTTP {response.status_code} for {url}")
                if _looks_blocked(html):
                    raise FetchError(f"Blocked/empty response for {url}")
                return html
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                logger.warning("Fetch attempt %s/%s failed for %s: %s", attempt, config.MAX_RETRIES, url, exc)
        raise FetchError(f"Failed after {config.MAX_RETRIES} attempts: {url}") from last_exc


_thread_local = threading.local()


def get_thread_client() -> G4WClient:
    """One reusable client per worker thread (keeps its connection pool alive)."""
    client = getattr(_thread_local, "client", None)
    if client is None:
        client = G4WClient()
        _thread_local.client = client
    return client

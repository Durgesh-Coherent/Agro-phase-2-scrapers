"""Playwright browser session with persistent storage state."""

from __future__ import annotations

import logging
import time
from typing import Any

from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright

from src.config_loader import browser_state_path, load_settings

logger = logging.getLogger(__name__)

BASE_URL = "https://www.tradeholding.net"
HOME_URL = f"{BASE_URL}/default.cgi/"


class BrowserSession:
    def __init__(self, country_slug: str, headless: bool = True, interactive_warmup: bool = False):
        self.headless = headless
        self.interactive_warmup = interactive_warmup
        self.settings = load_settings()
        self.state_path = browser_state_path(country_slug)
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None
        self._fetch_count = 0

    def __enter__(self) -> "BrowserSession":
        self.start()
        return self

    def __exit__(self, *args: Any) -> None:
        self.stop()

    def start(self) -> None:
        self._playwright = sync_playwright().start()
        self._browser = self._playwright.chromium.launch(
            headless=self.headless,
            args=["--disable-blink-features=AutomationControlled"],
        )
        kwargs: dict[str, Any] = {
            "user_agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "viewport": {"width": 1280, "height": 900},
            "locale": "en-US",
        }
        if self.state_path.exists():
            kwargs["storage_state"] = str(self.state_path)
        self._context = self._browser.new_context(**kwargs)
        self._context.set_default_timeout(90000)
        self._page = self._context.new_page()
        self._warm_up()

    def stop(self) -> None:
        if self._page:
            self._page.close()
            self._page = None
        if self._context:
            try:
                self._save_state()
            except Exception as exc:
                logger.warning("Failed to save browser state: %s", exc)
            self._context.close()
        if self._browser:
            self._browser.close()
        if self._playwright:
            self._playwright.stop()
        self._context = None
        self._browser = None
        self._playwright = None

    def _save_state(self) -> None:
        if self._context:
            self._context.storage_state(path=str(self.state_path))

    def _maybe_save_state(self) -> None:
        every = int(self.settings.get("cookie_save_every_n_fetches", 25))
        self._fetch_count += 1
        if self._fetch_count % every == 0:
            self._save_state()

    def _is_verification_page(self, html: str) -> bool:
        lower = html.lower()
        return (
            "verifying your browser" in lower
            or ("please wait" in lower and "tradeholding" not in lower and "company" not in lower)
        )

    def _is_hard_blocked(self, body_lower: str) -> bool:
        """Avoid false positives from recaptcha script tags on normal pages."""
        if "access denied" in body_lower and "tradeholding" not in body_lower:
            return True
        if "<title>403" in body_lower or "403 forbidden" in body_lower:
            return True
        if "verify you are human" in body_lower and "members login" not in body_lower:
            return True
        return False

    def _is_rejection_page(self, body_lower: str) -> bool:
        """Site's own "no results" / query-rejected pages (e.g. searchterm too wide).

        These are fully loaded, stable pages — not an error, not a bot check — just
        a signal that this particular search returns nothing. Treat them as ready
        immediately instead of polling the full wait window.
        """
        return (
            "is too wide" in body_lower
            or "please try some different terms" in body_lower
            or "no matches found" in body_lower
            or "0 companies found" in body_lower
        )

    def _is_ready_page(self, html: str) -> bool:
        lower = html.lower()
        if "<title>403" in lower or "403 forbidden" in lower:
            return False
        if self._is_verification_page(html):
            return False
        if self._is_rejection_page(lower):
            return True
        return (
            "members login" in lower
            or "company directory" in lower
            or "companies found" in lower
            or "companyid/" in lower
        )

    def _wait_for_ready(self, page: Page, max_wait_s: int = 45) -> None:
        for _ in range(max_wait_s):
            try:
                html = page.content()
            except Exception:
                # Page is mid-navigation (real transition, or a background ad/analytics
                # iframe navigating) — not ready yet, just try again next tick.
                page.wait_for_timeout(1000)
                continue
            if self._is_verification_page(html):
                page.wait_for_timeout(1000)
                continue
            if self._is_ready_page(html):
                return
            if self._is_hard_blocked(html.lower()):
                return
            page.wait_for_timeout(1000)
        # Soft timeout — caller validates page content.
        return

    def _warm_up(self) -> None:
        assert self._page is not None
        logger.info("Warming up browser session on homepage...")
        try:
            response = self._page.goto(HOME_URL, wait_until="domcontentloaded", timeout=90000)
            status = response.status if response else 0
            if status == 403:
                logger.warning("Homepage returned HTTP 403 — site may block automated access.")

            if self.interactive_warmup:
                logger.info(
                    "Browser window open. If you see 'Verifying your browser' or 403 Forbidden, "
                    "wait for the real TradeHolding homepage to load (or refresh the page)."
                )
                input("Press ENTER when the homepage looks normal to save cookies and start scraping... ")
                self._wait_for_ready(self._page, max_wait_s=15)
            else:
                self._wait_for_ready(self._page, max_wait_s=30)

            self._page.wait_for_timeout(2000)
            self._save_state()
            logger.info("Browser session ready. Cookies saved to %s", self.state_path)
        except Exception as exc:
            logger.warning("Warm-up incomplete: %s", exc)

    def _revisit_home(self) -> None:
        assert self._page is not None
        try:
            self._page.goto(HOME_URL, wait_until="domcontentloaded", timeout=90000)
            self._page.wait_for_timeout(3000)
        except Exception as exc:
            logger.debug("Home revisit failed: %s", exc)

    def fetch_html(self, url: str) -> str:
        assert self._page is not None
        html = self._fetch_with_retries(self._page, url)
        self._maybe_save_state()
        return html

    def _content_with_navigation_retry(self, page: Page, tries: int = 5, wait_ms: int = 1200) -> str:
        """page.content() can raise "still navigating" even when the visible page is
        stable, because background ad/analytics iframes keep firing navigation events
        that Playwright's navigation-guarded content() snapshot treats as unsafe to read.

        Retry a few times (covers a real, brief page transition), then fall back to
        reading the DOM directly via evaluate(), which has no such guard.
        """
        last_exc: Exception | None = None
        for _ in range(tries):
            try:
                return page.content()
            except Exception as exc:
                last_exc = exc
                page.wait_for_timeout(wait_ms)
        try:
            return page.evaluate("() => document.documentElement.outerHTML")
        except Exception:
            pass
        assert last_exc is not None
        raise last_exc

    def _fetch_with_retries(self, page: Page, url: str) -> str:
        max_retries = int(self.settings.get("fetch_max_retries", 10))
        base_delay = float(self.settings.get("fetch_retry_base_seconds", 5))
        max_delay = float(self.settings.get("fetch_retry_max_seconds", 60))
        rate_delay = float(self.settings.get("fetch_retry_rate_limit_seconds", 90))
        block_codes = set(self.settings.get("block_http_codes", [403, 429, 502, 503]))

        last_error = ""
        for attempt in range(max_retries):
            try:
                response = page.goto(url, wait_until="domcontentloaded", timeout=90000)
                self._wait_for_ready(page, max_wait_s=30)
                page.wait_for_timeout(800)
                html = self._content_with_navigation_retry(page)
                body_lower = html.lower()

                if self._is_verification_page(html):
                    raise RuntimeError("Verification page still showing")

                status = response.status if response else 200
                if status in block_codes:
                    delay = rate_delay if status == 429 else min(base_delay * (2 ** attempt), max_delay)
                    logger.warning("HTTP %s for %s — retry in %.0fs", status, url, delay)
                    if status == 403:
                        self._revisit_home()
                    time.sleep(delay)
                    continue

                if status == 403 or self._is_hard_blocked(body_lower):
                    delay = min(base_delay * (2 ** attempt), max_delay)
                    logger.warning("Blocked response for %s — retry in %.0fs", url, delay)
                    self._revisit_home()
                    time.sleep(delay)
                    continue

                return html
            except Exception as exc:
                last_error = str(exc)
                delay = min(base_delay * (2 ** attempt), max_delay)
                logger.warning("Fetch attempt %d failed for %s: %s", attempt + 1, url, exc)
                if attempt >= 2:
                    # Repeated failures on the same URL usually mean a stuck
                    # redirect/challenge loop — revisiting home first gives the
                    # next attempt a clean page to navigate away from.
                    self._revisit_home()
                time.sleep(delay)

        raise RuntimeError(f"Failed to fetch {url} after {max_retries} attempts: {last_error}")

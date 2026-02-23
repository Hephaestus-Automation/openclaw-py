"""Browser control module using Playwright."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from openclaw.infra.errors import RuntimeError

if TYPE_CHECKING:
    from playwright.async_api import Browser, BrowserContext, Page


class BrowserError(RuntimeError):
    """Browser-related error."""

    def __init__(self, message: str = "Browser error") -> None:
        super().__init__(message)


@dataclass
class BrowserConfig:
    """Configuration for browser controller."""

    headless: bool = True
    viewport_width: int = 1280
    viewport_height: int = 720
    user_agent: str | None = None
    timeout: int = 30


class BrowserController:
    """Async browser controller using Playwright."""

    def __init__(self, config: BrowserConfig | None = None) -> None:
        self.config = config or BrowserConfig()
        self._playwright: Any | None = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None

    async def __aenter__(self) -> BrowserController:
        await self.start()
        return self

    async def __aexit__(self, *_args: object) -> None:
        await self.stop()

    async def start(self) -> None:
        """Start the browser."""
        from playwright.async_api import async_playwright

        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=self.config.headless,
        )
        self._context = await self._browser.new_context(
            viewport={
                "width": self.config.viewport_width,
                "height": self.config.viewport_height,
            },
            user_agent=self.config.user_agent,
        )
        self._page = await self._context.new_page()
        self._page.set_default_timeout(self.config.timeout * 1000)

    async def stop(self) -> None:
        """Stop the browser and cleanup resources."""
        if self._context:
            await self._context.close()
            self._context = None
        if self._browser:
            await self._browser.close()
            self._browser = None
        if self._playwright:
            await self._playwright.stop()
            self._playwright = None
        self._page = None

    async def navigate(self, url: str) -> None:
        """Navigate to a URL."""
        if not self._page:
            raise BrowserError("Browser not started")
        await self._page.goto(url, wait_until="networkidle")

    async def click(self, selector: str) -> None:
        """Click an element."""
        if not self._page:
            raise BrowserError("Browser not started")
        await self._page.click(selector)

    async def type(self, selector: str, text: str) -> None:
        """Type text into an element."""
        if not self._page:
            raise BrowserError("Browser not started")
        await self._page.fill(selector, text)

    async def screenshot(self, path: str | None = None) -> bytes | None:
        """Take a screenshot. Returns bytes if no path specified."""
        if not self._page:
            raise BrowserError("Browser not started")
        if path:
            await self._page.screenshot(path=path, full_page=True)
            return None
        return await self._page.screenshot(full_page=True)

    async def get_content(self) -> str:
        """Get page HTML content."""
        if not self._page:
            raise BrowserError("Browser not started")
        return await self._page.content()

    async def get_text(self) -> str:
        """Get page text content."""
        if not self._page:
            raise BrowserError("Browser not started")
        return await self._page.inner_text("body")

    async def wait_for_selector(self, selector: str, timeout: int | None = None) -> None:
        """Wait for an element to appear."""
        if not self._page:
            raise BrowserError("Browser not started")
        await self._page.wait_for_selector(selector, timeout=timeout)

    async def evaluate(self, script: str) -> Any:
        """Execute JavaScript on the page."""
        if not self._page:
            raise BrowserError("Browser not started")
        return await self._page.evaluate(script)

    @property
    def url(self) -> str:
        """Get current URL."""
        if not self._page:
            raise BrowserError("Browser not started")
        return self._page.url

    @property
    def title(self) -> str:
        """Get page title."""
        if not self._page:
            raise BrowserError("Browser not started")
        return self._page.title()

"""Tests for browser control module."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from openclaw.browser import BrowserConfig, BrowserController, BrowserError


class TestBrowserConfig:
    def test_default_config(self) -> None:
        config = BrowserConfig()
        assert config.headless is True
        assert config.viewport_width == 1280
        assert config.viewport_height == 720
        assert config.user_agent is None
        assert config.timeout == 30

    def test_custom_config(self) -> None:
        config = BrowserConfig(
            headless=False,
            viewport_width=1920,
            viewport_height=1080,
            user_agent="TestAgent",
            timeout=60,
        )
        assert config.headless is False
        assert config.viewport_width == 1920
        assert config.viewport_height == 1080
        assert config.user_agent == "TestAgent"
        assert config.timeout == 60


class TestBrowserController:
    @pytest.mark.asyncio
    async def test_init(self) -> None:
        controller = BrowserController()
        assert controller.config.headless is True
        assert controller._page is None

    @pytest.mark.asyncio
    async def test_init_with_config(self) -> None:
        config = BrowserConfig(headless=False)
        controller = BrowserController(config)
        assert controller.config.headless is False

    @pytest.mark.asyncio
    async def test_navigate_raises_when_not_started(self) -> None:
        controller = BrowserController()
        with pytest.raises(BrowserError, match="Browser not started"):
            await controller.navigate("https://example.com")

    @pytest.mark.asyncio
    async def test_click_raises_when_not_started(self) -> None:
        controller = BrowserController()
        with pytest.raises(BrowserError, match="Browser not started"):
            await controller.click("#button")

    @pytest.mark.asyncio
    async def test_type_raises_when_not_started(self) -> None:
        controller = BrowserController()
        with pytest.raises(BrowserError, match="Browser not started"):
            await controller.type("#input", "text")

    @pytest.mark.asyncio
    async def test_screenshot_raises_when_not_started(self) -> None:
        controller = BrowserController()
        with pytest.raises(BrowserError, match="Browser not started"):
            await controller.screenshot()

    @pytest.mark.asyncio
    async def test_get_content_raises_when_not_started(self) -> None:
        controller = BrowserController()
        with pytest.raises(BrowserError, match="Browser not started"):
            await controller.get_content()

    @pytest.mark.asyncio
    async def test_url_raises_when_not_started(self) -> None:
        controller = BrowserController()
        with pytest.raises(BrowserError, match="Browser not started"):
            _ = controller.url

    @pytest.mark.asyncio
    async def test_title_raises_when_not_started(self) -> None:
        controller = BrowserController()
        with pytest.raises(BrowserError, match="Browser not started"):
            _ = controller.title

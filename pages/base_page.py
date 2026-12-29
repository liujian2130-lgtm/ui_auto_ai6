"""Shared page-object behavior; business locators belong in subclasses."""

from __future__ import annotations

from urllib.parse import urlsplit

from loguru import logger
from playwright.sync_api import Locator, Page

from common.config import ConfigError, Settings, get_settings


def _path_for_log(target: str) -> str:
    """Log route information while dropping queries, secrets and user info."""

    parsed = urlsplit(target)
    path = parsed.path or "/"
    fragment_route = parsed.fragment.split("?", 1)[0]
    if fragment_route.startswith("/"):
        return f"{path}#{fragment_route}"
    return path


class BasePage:
    """Thin wrapper around Playwright Page for navigation and common actions."""

    def __init__(self, page: Page, settings: Settings | None = None) -> None:
        self.page = page
        self.settings = settings or get_settings()

    def _wait_between_steps(self) -> None:
        """Pause after a UI action so consecutive operation steps are spaced out."""

        self.page.wait_for_timeout(self.settings.step_wait_ms)

    def goto(self, path: str = "/") -> None:
        """Navigate to an absolute URL or a path relative to the context base URL."""

        if not urlsplit(path).scheme and not self.settings.base_url:
            raise ConfigError(
                "使用相对地址导航前必须设置 BASE_URL，"
                "或者向 goto() 传入包含 http/https 协议的绝对地址。"
            )

        logger.info("打开页面：{}", _path_for_log(path))
        self.page.goto(path)
        self._wait_between_steps()

    def click(self, locator: Locator, *, description: str = "页面元素") -> None:
        logger.info("点击{}", description)
        locator.click()
        self._wait_between_steps()

    def fill(
        self,
        locator: Locator,
        value: str,
        *,
        description: str = "输入框",
    ) -> None:
        # Never log input values by default: they may be passwords or tokens.
        logger.info("填写{}（不记录内容）", description)
        locator.fill(value)
        self._wait_between_steps()

    def get_text(self, locator: Locator, *, description: str = "元素") -> str:
        logger.debug("读取{}文本（不记录内容）", description)
        return locator.inner_text()

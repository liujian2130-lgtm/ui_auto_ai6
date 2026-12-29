"""Playwright browser lifecycle and context helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from loguru import logger
from playwright.sync_api import (
    Browser,
    BrowserContext,
    Page,
    Playwright,
    sync_playwright,
)

from common.config import Settings


class BrowserStartupError(RuntimeError):
    """Raised when Playwright or the selected browser cannot be started."""


class BrowserManager:
    """Own one Playwright Browser and clean up partial startup safely."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None

    def start(self) -> Browser:
        if self._browser is not None:
            return self._browser

        try:
            self._playwright = sync_playwright().start()
            browser_type = getattr(self._playwright, self._settings.browser_name)
            self._browser = browser_type.launch(headless=self._settings.headless)
        except Exception as exc:
            logger.error("浏览器启动失败：{}", exc)
            self.stop()
            browser_name = self._settings.browser_name
            raise BrowserStartupError(
                f"无法启动 {browser_name}（headless={self._settings.headless}）。"
                "请确认依赖已安装，并执行 "
                f"`python -m playwright install {browser_name}` 安装浏览器。"
                f" 原始错误：{exc}"
            ) from exc

        mode = "无头" if self._settings.headless else "有头"
        logger.info("浏览器已启动：{}（{}模式）", self._settings.browser_name, mode)
        return self._browser

    def stop(self) -> None:
        """Close browser and Playwright, logging cleanup errors without raising."""

        browser, playwright = self._browser, self._playwright
        self._browser = None
        self._playwright = None

        if browser is not None:
            try:
                browser.close()
                logger.info("浏览器已关闭")
            except Exception as exc:
                logger.warning("关闭浏览器时发生异常（已忽略，以免覆盖测试结果）：{}", exc)

        if playwright is not None:
            try:
                playwright.stop()
            except Exception as exc:
                logger.warning("停止 Playwright 时发生异常（已忽略）：{}", exc)


def create_context(
    browser: Browser,
    settings: Settings,
    *,
    storage_state: Path | dict[str, Any] | None = None,
) -> BrowserContext:
    """Create a fresh context with framework timeouts and optional saved login."""

    options: dict[str, Any] = {}
    if settings.base_url:
        options["base_url"] = settings.base_url
    if storage_state is not None:
        # Playwright accepts either a snapshot file path or an in-memory dict.
        options["storage_state"] = (
            str(storage_state) if isinstance(storage_state, Path) else storage_state
        )

    try:
        context = browser.new_context(**options)
    except Exception as exc:
        if storage_state is not None:
            raise RuntimeError(
                f"创建浏览器上下文时无法加载登录状态快照 {storage_state}：{exc}"
            ) from exc
        raise

    try:
        context.set_default_timeout(settings.action_timeout_ms)
        context.set_default_navigation_timeout(settings.navigation_timeout_ms)
    except Exception:
        close_context_safely(context)
        raise

    login_mode = "已加载登录状态" if storage_state is not None else "未加载登录状态"
    logger.info("浏览器上下文已创建（{}）", login_mode)
    return context


def close_page_safely(page: Page) -> None:
    """Close a page without allowing cleanup errors to mask test results."""

    try:
        page.close()
    except Exception as exc:
        logger.debug("关闭页面时发生异常（已忽略）：{}", exc)


def close_context_safely(context: BrowserContext) -> None:
    """Close a context without allowing cleanup errors to mask test results."""

    try:
        context.close()
    except Exception as exc:
        logger.debug("关闭浏览器上下文时发生异常（已忽略）：{}", exc)

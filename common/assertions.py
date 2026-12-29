"""Auto-retrying UI assertions with Loguru-backed failure diagnostics."""

from __future__ import annotations

from re import Pattern

from loguru import logger
from playwright.sync_api import Locator, Page, expect


class UiAssertions:
    """Common browser assertions bound to one configured timeout."""

    def __init__(self, timeout_ms: int) -> None:
        if timeout_ms <= 0:
            raise ValueError("timeout_ms must be a positive integer")
        self.timeout_ms = timeout_ms

    def _label(self, action: str, message: str | None) -> str:
        return f"{action}（{message}）" if message else action

    def assert_visible(
        self,
        locator: Locator,
        *,
        message: str | None = None,
    ) -> None:
        label = self._label("断言元素可见", message)
        try:
            expect(locator, message=message).to_be_visible(timeout=self.timeout_ms)
        except AssertionError:
            logger.error("断言失败：{}", label)
            raise
        logger.debug("断言通过：{}", label)

    def assert_hidden(
        self,
        locator: Locator,
        *,
        message: str | None = None,
    ) -> None:
        label = self._label("断言元素隐藏", message)
        try:
            expect(locator, message=message).to_be_hidden(timeout=self.timeout_ms)
        except AssertionError:
            logger.error("断言失败：{}", label)
            raise
        logger.debug("断言通过：{}", label)

    def assert_text(
        self,
        locator: Locator,
        expected: str,
        *,
        exact: bool = False,
        message: str | None = None,
    ) -> None:
        label = self._label("断言元素文本", message)
        try:
            if exact:
                expect(locator, message=message).to_have_text(
                    expected, timeout=self.timeout_ms
                )
            else:
                expect(locator, message=message).to_contain_text(
                    expected, timeout=self.timeout_ms
                )
        except AssertionError:
            logger.error("断言失败：{}", label)
            raise
        logger.debug("断言通过：{}", label)

    def assert_value(
        self,
        locator: Locator,
        expected: str,
        *,
        message: str | None = None,
    ) -> None:
        label = self._label("断言输入框的值", message)
        try:
            expect(locator, message=message).to_have_value(
                expected, timeout=self.timeout_ms
            )
        except AssertionError:
            logger.error("断言失败：{}", label)
            raise
        logger.debug("断言通过：{}", label)

    def assert_url(
        self,
        page: Page,
        expected: str | Pattern[str],
        *,
        message: str | None = None,
    ) -> None:
        label = self._label("断言页面地址", message)
        try:
            expect(page, message=message).to_have_url(
                expected, timeout=self.timeout_ms
            )
        except AssertionError:
            logger.error("断言失败：{}", label)
            raise
        logger.debug("断言通过：{}", label)

"""Session-scoped Playwright and browser fixtures."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from playwright.sync_api import Browser

from common.browser import BrowserManager
from common.config import Settings, get_settings


@pytest.fixture(scope="session")
def settings() -> Settings:
    return get_settings()


@pytest.fixture(scope="session")
def browser(settings: Settings) -> Iterator[Browser]:
    manager = BrowserManager(settings)
    browser_instance = manager.start()
    try:
        yield browser_instance
    finally:
        manager.stop()

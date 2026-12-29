"""Per-test page fixtures with failure evidence and POM injection."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import Browser, Page

from common.assertions import UiAssertions
from common.browser import (
    close_context_safely,
    close_page_safely,
    create_context,
)
from common.config import Settings
from pages.base_page import BasePage


def _register_page(request: pytest.FixtureRequest, page: Page) -> None:
    pages = getattr(request.node, "_ui_pages", None)
    if pages is None:
        pages = []
        setattr(request.node, "_ui_pages", pages)
    pages.append(page)


def _unregister_page(request: pytest.FixtureRequest, page: Page) -> None:
    pages = getattr(request.node, "_ui_pages", None)
    if pages is not None and page in pages:
        pages.remove(page)


@contextmanager
def managed_page(
    browser: Browser,
    settings: Settings,
    request: pytest.FixtureRequest,
    *,
    storage_state: Path | dict[str, Any] | None = None,
) -> Iterator[Page]:
    """Open a context/page, capture evidence on failure, then close both."""

    context = None
    page = None

    try:
        context = create_context(browser, settings, storage_state=storage_state)
        page = context.new_page()
        _register_page(request, page)
        yield page
    finally:
        if page is not None:
            _unregister_page(request, page)
            close_page_safely(page)
        if context is not None:
            close_context_safely(context)


@pytest.fixture
def page(
    browser: Browser,
    settings: Settings,
    request: pytest.FixtureRequest,
) -> Iterator[Page]:
    """A clean page/context for each test, without saved login state."""

    with managed_page(browser, settings, request) as current_page:
        yield current_page


@pytest.fixture
def base_page(page: Page, settings: Settings) -> BasePage:
    """Inject the common page-object base for the current test page."""

    return BasePage(page, settings)


@pytest.fixture
def ui_assert(settings: Settings) -> UiAssertions:
    """Common UI assertions using the configured action timeout."""

    return UiAssertions(settings.action_timeout_ms)

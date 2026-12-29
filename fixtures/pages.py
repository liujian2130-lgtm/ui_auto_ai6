"""Business page-object fixtures."""

from __future__ import annotations

import pytest
from playwright.sync_api import Page

from common.config import Settings
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage
from pages.order_fulfillment_page import OrderFulfillmentPage


@pytest.fixture
def login_page(page: Page, settings: Settings) -> LoginPage:
    """Inject the login page for the current unauthenticated test page."""

    return LoginPage(page, settings)


@pytest.fixture
def dashboard_page(page: Page, settings: Settings) -> DashboardPage:
    """Inject the post-login dashboard for the current page."""

    return DashboardPage(page, settings)


@pytest.fixture
def order_fulfillment_page(page: Page, settings: Settings) -> OrderFulfillmentPage:
    """Inject the 应收管理 > 订单履约记录 page for the current page."""

    return OrderFulfillmentPage(page, settings)

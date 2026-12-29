"""Business page-object fixtures."""

from __future__ import annotations

import pytest
from playwright.sync_api import Page

from common.config import Settings
from pages.clearing_bill_page import ClearingBillPage
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage
from pages.order_fulfillment_page import OrderFulfillmentPage
from pages.supplier_bill_page import SupplierBillPage


@pytest.fixture
def login_page(page: Page, settings: Settings) -> LoginPage:
    """Inject the login page for the current unauthenticated test page."""

    return LoginPage(page, settings)


@pytest.fixture
def dashboard_page(logged_in_page: Page, settings: Settings) -> DashboardPage:
    """Inject the dashboard for the current logged-in page."""

    return DashboardPage(logged_in_page, settings)


@pytest.fixture
def order_fulfillment_page(
    logged_in_page: Page,
    settings: Settings,
) -> OrderFulfillmentPage:
    """Inject the 应收管理 > 订单履约记录 page for the current logged-in page."""

    return OrderFulfillmentPage(logged_in_page, settings)


@pytest.fixture
def supplier_bill_page(
    logged_in_page: Page,
    settings: Settings,
) -> SupplierBillPage:
    """Inject the 应付管理 > 供应商应付账单 page for the current logged-in page."""

    return SupplierBillPage(logged_in_page, settings)


@pytest.fixture
def clearing_bill_page(
    logged_in_page: Page,
    settings: Settings,
) -> ClearingBillPage:
    """Inject the 应付管理 > 清分单管理 page for the current logged-in page."""

    return ClearingBillPage(logged_in_page, settings)

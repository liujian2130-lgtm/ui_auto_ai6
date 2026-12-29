"""Page object for 应收管理 > 订单履约记录."""

from __future__ import annotations

from playwright.sync_api import Locator, Page

from common.config import Settings
from pages.base_page import BasePage


class OrderFulfillmentPage(BasePage):
    """Navigation, order-number filter and query result markers."""

    def __init__(self, page: Page, settings: Settings | None = None) -> None:
        super().__init__(page, settings)
        self.receivables_menu: Locator = page.get_by_role(
            "menuitem",
            name="应收管理",
            exact=True,
        )
        self.order_fulfillment_menu: Locator = page.get_by_role(
            "menuitem",
            name="订单履约记录",
            exact=True,
        )
        self.order_number_input: Locator = page.get_by_role(
            "textbox",
            name="萝卜头订单号",
            exact=True,
        )
        self.query_button: Locator = page.get_by_role(
            "button",
            name="查询",
            exact=True,
        )
        self.total_count: Locator = page.locator(".el-pagination__total")

    def open_order_fulfillment(self) -> None:
        """Expand 应收管理 when needed, then select 订单履约记录."""

        if self.receivables_menu.get_attribute("aria-expanded") != "true":
            self.click(self.receivables_menu, description="应收管理菜单")
        self.click(self.order_fulfillment_menu, description="订单履约记录菜单")

    def fill_order_number(self, order_number: str) -> None:
        self.fill(self.order_number_input, order_number, description="萝卜头订单号")

    def search(self) -> None:
        self.click(self.query_button, description="查询按钮")

    def order_row(self, order_number: str) -> Locator:
        """Return the result row containing the requested order number."""

        return self.page.get_by_role("row").filter(has_text=order_number)

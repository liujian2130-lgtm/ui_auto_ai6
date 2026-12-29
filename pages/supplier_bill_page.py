"""Page object for 应付管理 > 供应商应付账单."""

from __future__ import annotations

from playwright.sync_api import Locator, Page

from common.config import Settings
from pages.base_page import BasePage


class SupplierBillPage(BasePage):
    """Navigation, bill-number filter and query result markers."""

    def __init__(self, page: Page, settings: Settings | None = None) -> None:
        super().__init__(page, settings)
        self.payables_menu: Locator = page.get_by_role(
            "menuitem",
            name="应付管理",
            exact=True,
        )
        self.supplier_bill_menu: Locator = page.get_by_role(
            "menuitem",
            name="供应商应付账单",
            exact=True,
        )
        self.bill_number_input: Locator = page.get_by_role(
            "textbox",
            name="应付账单号",
            exact=True,
        )
        self.query_button: Locator = page.get_by_role(
            "button",
            name="查询",
            exact=True,
        )
        self.total_count: Locator = page.locator(".el-pagination__total")

    def open_supplier_bill(self) -> None:
        """Expand 应付管理 when needed, then select 供应商应付账单."""

        if self.payables_menu.get_attribute("aria-expanded") != "true":
            self.click(self.payables_menu, description="应付管理菜单")
        self.click(self.supplier_bill_menu, description="供应商应付账单菜单")

    def fill_bill_number(self, bill_number: str) -> None:
        self.fill(self.bill_number_input, bill_number, description="应付账单号")

    def search(self) -> None:
        self.click(self.query_button, description="查询按钮")

    def bill_row(self, bill_number: str) -> Locator:
        """Return the result row containing the requested bill number."""

        return self.page.get_by_role("row").filter(has_text=bill_number)

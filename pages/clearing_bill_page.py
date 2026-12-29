"""Page object for 应付管理 > 清分单管理."""

from __future__ import annotations

import re

from playwright.sync_api import Locator, Page

from common.config import Settings
from pages.base_page import BasePage


class ClearingBillPage(BasePage):
    """Navigation, query area and export action for clearing bills."""

    EXPORT_PAGE_URL_PATTERN = re.compile(
        r"/#/module/settlement/import-export(?:$|[?#])"
    )

    def __init__(self, page: Page, settings: Settings | None = None) -> None:
        super().__init__(page, settings)
        self.payables_menu: Locator = page.get_by_role(
            "menuitem",
            name="应付管理",
            exact=True,
        )
        self.clearing_bill_menu: Locator = page.get_by_role(
            "menuitem",
            name="清分单管理",
            exact=True,
        )
        self.clearing_bill_filter: Locator = page.get_by_role(
            "textbox",
            name="萝卜头订单号",
            exact=True,
        )
        self.export_button: Locator = page.get_by_role(
            "button",
            name="导出",
            exact=True,
        )
        self.export_page_breadcrumb: Locator = page.get_by_role(
            "navigation",
            name="面包屑导航",
        ).get_by_role(
            "button",
            name="导入导出",
            exact=True,
        )

    def open_clearing_bill(self) -> None:
        """Expand 应付管理 when needed, then select 清分单管理."""

        if self.payables_menu.get_attribute("aria-expanded") != "true":
            self.click(self.payables_menu, description="应付管理菜单")
        self.click(self.clearing_bill_menu, description="清分单管理菜单")

    def export_current_page(self) -> None:
        """Submit the current-page export task."""

        self.click(self.export_button, description="导出按钮")

"""Page object for the post-login finance-centre dashboard."""

from __future__ import annotations

from playwright.sync_api import Locator, Page

from common.config import Settings
from pages.base_page import BasePage


class DashboardPage(BasePage):
    """Module cards shown on the dashboard after login."""

    def __init__(self, page: Page, settings: Settings | None = None) -> None:
        super().__init__(page, settings)
        self.settlement_center_link: Locator = page.get_by_role(
            "link",
            name="结算中心",
        )

    def open_settlement_center(self) -> None:
        self.click(self.settlement_center_link, description="结算中心模块")

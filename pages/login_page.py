"""Page object for the finance-centre phone/password login page."""

from __future__ import annotations

import re

from playwright.sync_api import Locator, Page

from common.config import Settings
from pages.base_page import BasePage


class LoginPage(BasePage):
    """Locators and actions for the login page and its post-login markers."""

    LOGIN_PATH = "/#/login"
    DASHBOARD_URL_PATTERN = re.compile(r"/#/dashboard(?:$|\?)")

    def __init__(self, page: Page, settings: Settings | None = None) -> None:
        super().__init__(page, settings)
        self.username_input: Locator = page.get_by_placeholder("请输入手机号码")
        self.password_input: Locator = page.get_by_placeholder("请输入登录密码")
        self.login_button: Locator = page.get_by_role(
            "button",
            name="登录系统",
            exact=True,
        )
        self.user_menu: Locator = page.get_by_role(
            "button",
            name="用户菜单",
            exact=True,
        )
        self.dashboard_heading: Locator = page.get_by_role(
            "heading",
            name="功能入口",
            level=1,
            exact=True,
        )

    def open(self) -> None:
        self.goto(self.LOGIN_PATH)

    def fill_username(self, username: str) -> None:
        self.fill(self.username_input, username, description="手机号码")

    def fill_password(self, password: str) -> None:
        self.fill(self.password_input, password, description="登录密码")

    def submit(self) -> None:
        self.click(self.login_button, description="登录按钮")

    def login(self, username: str, password: str) -> None:
        """Fill both credentials and submit the login form."""

        self.fill_username(username)
        self.fill_password(password)
        self.submit()

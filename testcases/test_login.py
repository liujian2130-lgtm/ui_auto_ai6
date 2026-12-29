"""TC001: user login with the phone number and password."""

from __future__ import annotations

import allure
import pytest

from common.assertions import UiAssertions
from fixtures.auth import LoginCredentials, SessionAuth
from pages.login_page import LoginPage


@pytest.mark.login
@allure.epic("财务中心")
@allure.feature("用户登录")
@allure.story("手机号码密码登录")
@allure.title("TC001 用户登录")
@allure.severity(allure.severity_level.CRITICAL)
def test_tc001_user_login(
    login_page: LoginPage,
    login_credentials: LoginCredentials,
    session_auth: SessionAuth,
    ui_assert: UiAssertions,
) -> None:
    with allure.step("打开系统网站并进入登录页面"):
        login_page.open()
        ui_assert.assert_visible(login_page.login_button, message="登录页面已打开")

    with allure.step("输入用户名和密码"):
        login_page.fill_username(login_credentials.username)
        login_page.fill_password(login_credentials.password)

    with allure.step("点击登录按钮"):
        login_page.submit()

    with allure.step("检查登录是否成功"):
        ui_assert.assert_url(
            login_page.page,
            LoginPage.DASHBOARD_URL_PATTERN,
            message="登录后进入功能入口页",
        )
        ui_assert.assert_visible(
            login_page.user_menu,
            message="页面顶部显示用户菜单",
        )
        ui_assert.assert_visible(
            login_page.dashboard_heading,
            message="功能入口标题可见",
        )

    with allure.step("保存登录状态供后续用例复用"):
        session_auth.capture_page(login_page.page)

"""Order002: query an order by its Robo order number."""

from __future__ import annotations

import allure
import pytest

from common.assertions import UiAssertions
from fixtures.auth import LoginCredentials
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage
from pages.order_fulfillment_page import OrderFulfillmentPage


@pytest.mark.order
@allure.epic("财务中心")
@allure.feature("应收管理")
@allure.story("订单履约记录")
@allure.title("Order002 订单号查询")
@allure.severity(allure.severity_level.NORMAL)
def test_order002_order_number_query(
    login_page: LoginPage,
    login_credentials: LoginCredentials,
    dashboard_page: DashboardPage,
    order_fulfillment_page: OrderFulfillmentPage,
    robo_order_no: str,
    ui_assert: UiAssertions,
) -> None:
    with allure.step("打开财务系统网站"):
        login_page.open()

    with allure.step("登录"):
        login_page.login(login_credentials.username, login_credentials.password)
        ui_assert.assert_url(
            login_page.page,
            LoginPage.DASHBOARD_URL_PATTERN,
            message="登录成功",
        )

    with allure.step("选择结算中心模块"):
        dashboard_page.open_settlement_center()

    with allure.step("进入应收管理——订单履约记录"):
        order_fulfillment_page.open_order_fulfillment()
        ui_assert.assert_visible(
            order_fulfillment_page.order_number_input,
            message="订单履约记录查询区已显示",
        )

    with allure.step("输入萝卜头订单号"):
        order_fulfillment_page.fill_order_number(robo_order_no)

    with allure.step("点击查询"):
        order_fulfillment_page.search()

    with allure.step("检查查询结果"):
        ui_assert.assert_visible(
            order_fulfillment_page.order_row(robo_order_no),
            message="结果列表中显示目标订单号",
        )
        ui_assert.assert_text(
            order_fulfillment_page.total_count,
            "共 1 条",
            exact=True,
            message="查询结果数量为 1 条",
        )

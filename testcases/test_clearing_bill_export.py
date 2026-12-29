"""Qfen001: export the current page data from 清分单管理."""

from __future__ import annotations

import allure
import pytest

from common.assertions import UiAssertions
from pages.clearing_bill_page import ClearingBillPage
from pages.dashboard_page import DashboardPage


@pytest.mark.clearing
@allure.epic("财务中心")
@allure.feature("应付管理")
@allure.story("清分单管理")
@allure.title("Qfen001 清分单导出功能")
@allure.severity(allure.severity_level.NORMAL)
def test_qfen001_clearing_bill_export(
    dashboard_page: DashboardPage,
    clearing_bill_page: ClearingBillPage,
    ui_assert: UiAssertions,
) -> None:
    with allure.step("使用已登录会话打开财务系统网站"):
        dashboard_page.goto("/#/dashboard")

    with allure.step("选择结算中心模块"):
        dashboard_page.open_settlement_center()

    with allure.step("进入应付管理——清分单管理"):
        clearing_bill_page.open_clearing_bill()
        ui_assert.assert_visible(
            clearing_bill_page.clearing_bill_filter,
            message="清分单管理查询区已显示",
        )

    with allure.step("点击导出按钮，导出当前页面数据"):
        clearing_bill_page.export_current_page()

    with allure.step("检查是否成功跳转到导出页面"):
        ui_assert.assert_url(
            clearing_bill_page.page,
            ClearingBillPage.EXPORT_PAGE_URL_PATTERN,
            message="已跳转到导入导出页面",
        )
        ui_assert.assert_visible(
            clearing_bill_page.export_page_breadcrumb,
            message="导入导出页面已显示",
        )

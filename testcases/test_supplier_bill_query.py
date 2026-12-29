"""Bill001: query a supplier payable bill by its payable bill number."""

from __future__ import annotations

import allure
import pytest

from common.assertions import UiAssertions
from pages.dashboard_page import DashboardPage
from pages.supplier_bill_page import SupplierBillPage


@pytest.mark.bill
@allure.epic("财务中心")
@allure.feature("应付管理")
@allure.story("供应商应付账单")
@allure.title("Bill001 供应商应付账单号查询")
@allure.severity(allure.severity_level.NORMAL)
def test_bill001_supplier_payable_bill_query(
    dashboard_page: DashboardPage,
    supplier_bill_page: SupplierBillPage,
    payable_bill_no: str,
    ui_assert: UiAssertions,
) -> None:
    with allure.step("使用已登录会话打开财务系统网站"):
        dashboard_page.goto("/#/dashboard")

    with allure.step("选择结算中心模块"):
        dashboard_page.open_settlement_center()

    with allure.step("进入应付管理——供应商应付账单"):
        supplier_bill_page.open_supplier_bill()
        ui_assert.assert_visible(
            supplier_bill_page.bill_number_input,
            message="供应商应付账单查询区已显示",
        )

    with allure.step("输入应付账单号"):
        supplier_bill_page.fill_bill_number(payable_bill_no)

    with allure.step("点击查询"):
        supplier_bill_page.search()

    with allure.step("检查查询结果"):
        ui_assert.assert_visible(
            supplier_bill_page.bill_row(payable_bill_no),
            message="结果列表中显示目标应付账单号",
        )
        ui_assert.assert_text(
            supplier_bill_page.total_count,
            "共 1 条",
            exact=True,
            message="查询结果数量为 1 条",
        )

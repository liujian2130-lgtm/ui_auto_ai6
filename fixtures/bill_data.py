"""Fixtures for supplier payable bill-query test data."""

from __future__ import annotations

import json

import pytest

from common.config import Settings


@pytest.fixture(scope="session")
def payable_bill_no(settings: Settings) -> str:
    """Read the supplier payable bill number used by Bill001."""

    path = settings.project_root / "testdata" / "supplier_bill_query.json"
    if not path.is_file():
        pytest.fail(f"未找到应付账单查询测试数据文件：{path}", pytrace=False)

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        pytest.fail(
            f"无法读取应付账单查询测试数据文件 {path}（{type(exc).__name__}）。",
            pytrace=False,
        )

    if not isinstance(data, dict):
        pytest.fail("应付账单查询测试数据必须是一个 JSON 对象。", pytrace=False)

    bill_no = data.get("payable_bill_no")
    if not isinstance(bill_no, str) or not bill_no.strip():
        pytest.fail(
            "应付账单查询测试数据缺少非空字符串字段 payable_bill_no。",
            pytrace=False,
        )
    return bill_no.strip()

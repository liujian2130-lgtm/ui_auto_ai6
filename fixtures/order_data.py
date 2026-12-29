"""Fixtures for order-query test data."""

from __future__ import annotations

import json

import pytest

from common.config import Settings


@pytest.fixture(scope="session")
def robo_order_no(settings: Settings) -> str:
    """Read the Robo order number used by Order002."""

    path = settings.project_root / "testdata" / "order_query.json"
    if not path.is_file():
        pytest.fail(f"未找到订单查询测试数据文件：{path}", pytrace=False)

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        pytest.fail(
            f"无法读取订单查询测试数据文件 {path}（{type(exc).__name__}）。",
            pytrace=False,
        )

    if not isinstance(data, dict):
        pytest.fail("订单查询测试数据必须是一个 JSON 对象。", pytrace=False)

    order_no = data.get("robo_order_no")
    if not isinstance(order_no, str) or not order_no.strip():
        pytest.fail(
            "订单查询测试数据缺少非空字符串字段 robo_order_no。",
            pytrace=False,
        )
    return order_no.strip()

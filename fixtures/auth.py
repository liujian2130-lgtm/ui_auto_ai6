"""Fixtures for login test data and a saved Playwright login state."""

from __future__ import annotations

import json
import os
from collections.abc import Iterator
from dataclasses import dataclass, field

import pytest
from playwright.sync_api import Browser, Page

from common.config import Settings
from fixtures.page import managed_page


@dataclass(frozen=True)
class LoginCredentials:
    """Account data for the login test; the password is omitted from repr."""

    username: str
    password: str = field(repr=False)


def _load_login_credentials(settings: Settings) -> LoginCredentials:
    env_username = os.getenv("LOGIN_USERNAME")
    env_password = os.getenv("LOGIN_PASSWORD")
    if env_username is not None or env_password is not None:
        username = (env_username or "").strip()
        password = env_password or ""
        if not username or not password:
            raise ValueError(
                "LOGIN_USERNAME 和 LOGIN_PASSWORD 必须同时设置且不能为空。"
            )
        return LoginCredentials(username=username, password=password)

    path = settings.login_data_path
    if not path.is_file():
        raise ValueError(
            f"未找到登录测试数据文件：{path}\n"
            "请创建包含 username 和 password 字段的 JSON 文件，"
            "或同时设置环境变量 LOGIN_USERNAME 和 LOGIN_PASSWORD。"
        )

    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ValueError(
            f"无法读取登录测试数据文件 {path}（{type(exc).__name__}）。"
        ) from None

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        raise ValueError(f"登录测试数据文件不是有效的 JSON：{path}") from None

    if not isinstance(data, dict):
        raise ValueError("登录测试数据必须是一个 JSON 对象。")

    username = data.get("username")
    password = data.get("password")
    if not isinstance(username, str) or not username.strip():
        raise ValueError("登录测试数据缺少非空字符串字段 username。")
    if not isinstance(password, str) or not password:
        raise ValueError("登录测试数据缺少非空字符串字段 password。")

    return LoginCredentials(username=username.strip(), password=password)


@pytest.fixture(scope="session")
def login_credentials(settings: Settings) -> LoginCredentials:
    """Resolve login credentials from the environment or ignored local JSON."""

    try:
        return _load_login_credentials(settings)
    except ValueError as exc:
        pytest.fail(f"登录测试数据不可用：{exc}", pytrace=False)


@pytest.fixture
def authenticated_page(
    browser: Browser,
    settings: Settings,
    request: pytest.FixtureRequest,
) -> Iterator[Page]:
    """A fresh context seeded from the saved storage state."""

    state_path = settings.auth_state_path
    if not state_path.is_file():
        pytest.fail(
            f"未找到登录状态快照：{state_path}\n"
            "如需登录状态，请在项目根目录执行：\n"
            f'playwright codegen --save-storage="{state_path}" <登录地址>\n'
            "完成登录并关闭浏览器后重试；不依赖登录的用例请改用 page Fixture。",
            pytrace=False,
        )

    with managed_page(
        browser,
        settings,
        request,
        storage_state=state_path,
    ) as current_page:
        yield current_page

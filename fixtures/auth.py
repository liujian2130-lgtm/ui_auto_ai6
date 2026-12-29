"""Fixtures for login test data and a saved Playwright login state."""

from __future__ import annotations

import json
import os
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any

import pytest
from loguru import logger
from playwright.sync_api import Browser, Page, expect

from common.browser import close_context_safely, close_page_safely, create_context
from common.config import Settings
from fixtures.page import managed_page
from pages.login_page import LoginPage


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


class SessionAuth:
    """Hold the storage state produced by the suite's single login."""

    def __init__(self) -> None:
        self._state: dict[str, Any] | None = None

    @property
    def state(self) -> dict[str, Any] | None:
        return self._state

    def capture_page(self, page: Page) -> None:
        """Capture cookies and local storage from a successfully logged-in page."""

        self._state = page.context.storage_state()
        logger.info("已保存登录会话状态，后续用例将复用该登录状态")

    def set_state(self, state: dict[str, Any]) -> None:
        self._state = state


@pytest.fixture(scope="session")
def session_auth() -> SessionAuth:
    """Session-wide holder shared by the login and business test cases."""

    return SessionAuth()


def _login_and_capture_state(
    browser: Browser,
    settings: Settings,
    credentials: LoginCredentials,
) -> dict[str, Any]:
    """Perform one real login and return its storage state."""

    context = None
    page = None
    try:
        context = create_context(browser, settings)
        page = context.new_page()
        login_page = LoginPage(page, settings)
        login_page.open()
        login_page.login(credentials.username, credentials.password)
        expect(page, message="自动登录后未进入功能入口页").to_have_url(
            LoginPage.DASHBOARD_URL_PATTERN,
            timeout=settings.action_timeout_ms,
        )
        return context.storage_state()
    finally:
        if page is not None:
            close_page_safely(page)
        if context is not None:
            close_context_safely(context)


@pytest.fixture
def logged_in_page(
    browser: Browser,
    settings: Settings,
    request: pytest.FixtureRequest,
    login_credentials: LoginCredentials,
    session_auth: SessionAuth,
) -> Iterator[Page]:
    """A fresh per-test context seeded from the suite's single login state."""

    state = session_auth.state
    if state is None:
        # Standalone business tests (e.g. ``-m order``) still log in only once.
        logger.info("会话中尚无登录状态，执行一次登录供当前及后续用例复用")
        state = _login_and_capture_state(browser, settings, login_credentials)
        session_auth.set_state(state)

    with managed_page(
        browser,
        settings,
        request,
        storage_state=state,
    ) as current_page:
        yield current_page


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

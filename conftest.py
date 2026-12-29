"""Root pytest configuration: plugins, logging and failure-evidence hooks."""

from __future__ import annotations

import pytest
from loguru import logger

from common.config import ConfigError, get_settings
from common.logger import configure_logging
from common.screenshot import capture_failure_evidence

pytest_plugins = [
    "fixtures.browser",
    "fixtures.page",
    "fixtures.auth",
    "fixtures.pages",
    "fixtures.order_data",
    "fixtures.bill_data",
]


def pytest_configure(config: pytest.Config) -> None:
    try:
        settings = get_settings()
    except ConfigError as exc:
        raise pytest.UsageError(f"环境配置错误：{exc}") from exc

    log_file = configure_logging(settings.logs_dir)
    mode = "无头" if settings.headless else "有头"
    base_url_state = "已配置" if settings.base_url else "未配置"
    logger.info("测试会话开始，日志文件：{}", log_file)
    logger.info(
        "浏览器：{}，模式：{}；BASE_URL：{}；操作超时：{} ms；导航超时：{} ms；"
        "操作间隔：{} ms",
        settings.browser_name,
        mode,
        base_url_state,
        settings.action_timeout_ms,
        settings.navigation_timeout_ms,
        settings.step_wait_ms,
    )


def pytest_collection_modifyitems(
    config: pytest.Config,
    items: list[pytest.Item],
) -> None:
    """Run login test cases first so business cases can reuse one login."""

    login_items = [item for item in items if item.get_closest_marker("login")]
    other_items = [item for item in items if not item.get_closest_marker("login")]
    if login_items:
        items[:] = login_items + other_items


def pytest_runtest_logstart(nodeid: str, location: tuple[str, int | None, str]) -> None:
    logger.info("开始用例：{}", nodeid)


def _capture_failure_evidence(item: pytest.Item) -> None:
    if getattr(item, "_ui_evidence_captured", False):
        return

    pages = list(getattr(item, "_ui_pages", ()))
    if not pages:
        return

    settings = get_settings()
    for page in pages:
        try:
            capture_failure_evidence(
                page,
                item.nodeid,
                settings.screenshots_dir,
            )
        except Exception as exc:
            # Evidence collection must never replace the original test failure.
            logger.warning("收集失败截图时发生异常（不会覆盖原始错误）：{}", exc)
    setattr(item, "_ui_evidence_captured", True)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo) -> None:
    """Store phase reports for fixtures and write a compact test result log."""

    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)

    if report.when == "setup":
        if report.failed:
            logger.error("准备阶段失败：{}", item.nodeid)
        elif report.skipped:
            logger.info("用例跳过（准备阶段）：{}", item.nodeid)
    elif report.when == "call":
        if report.passed:
            logger.info("用例通过：{}（{:.3f}s）", item.nodeid, report.duration)
        elif report.failed:
            logger.error("用例失败：{}（{:.3f}s）", item.nodeid, report.duration)
        elif report.skipped:
            logger.info("用例跳过：{}", item.nodeid)
    elif report.when == "teardown" and report.failed:
        logger.error("清理阶段失败：{}", item.nodeid)

    if report.failed and report.when in {"setup", "call"}:
        _capture_failure_evidence(item)


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    logger.info("测试会话结束，pytest 退出码：{}", int(exitstatus))

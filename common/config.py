"""Environment-driven framework configuration.

Environment variables are read once per process through ``get_settings`` so that
paths and browser options stay consistent for the whole test session.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SUPPORTED_BROWSERS = ("chromium", "firefox", "webkit")
DEFAULT_BASE_URL = "https://sit-fss.robotees.tech"

_TRUE_VALUES = {"1", "true", "yes", "on"}
_FALSE_VALUES = {"0", "false", "no", "off"}


class ConfigError(ValueError):
    """Raised when an environment variable has an invalid value."""


def _read_env(name: str) -> str | None:
    value = os.getenv(name)
    if value is None:
        return None
    value = value.strip()
    return value or None


def _parse_bool(name: str, default: bool) -> bool:
    value = _read_env(name)
    if value is None:
        return default

    normalized = value.lower()
    if normalized in _TRUE_VALUES:
        return True
    if normalized in _FALSE_VALUES:
        return False
    raise ConfigError(
        f"{name} 必须是布尔值（true/false、yes/no、on/off 或 1/0），当前值：{value!r}"
    )


def _parse_positive_int(name: str, default: int) -> int:
    value = _read_env(name)
    if value is None:
        return default

    try:
        parsed = int(value)
    except ValueError as exc:
        raise ConfigError(f"{name} 必须是正整数，当前值：{value!r}") from exc
    if parsed <= 0:
        raise ConfigError(f"{name} 必须是正整数，当前值：{value!r}")
    return parsed


def _resolve_project_path(value: str) -> Path:
    path = Path(value).expanduser()
    return path if path.is_absolute() else PROJECT_ROOT / path


@dataclass(frozen=True)
class Settings:
    """Validated settings used by fixtures and framework helpers."""

    project_root: Path
    base_url: str
    browser_name: str
    headless: bool
    action_timeout_ms: int
    navigation_timeout_ms: int
    step_wait_ms: int
    auth_state_path: Path
    login_data_path: Path
    logs_dir: Path
    reports_dir: Path
    allure_results_dir: Path
    allure_report_dir: Path
    screenshots_dir: Path

    @classmethod
    def from_env(cls) -> "Settings":
        base_url = _read_env("BASE_URL") or DEFAULT_BASE_URL
        parsed = urlparse(base_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ConfigError(
                "BASE_URL 必须是包含 http/https 协议和主机名的绝对地址，"
                f"当前值：{base_url!r}"
            )

        browser_name = (_read_env("BROWSER") or "chromium").lower()
        if browser_name not in SUPPORTED_BROWSERS:
            supported = ", ".join(SUPPORTED_BROWSERS)
            raise ConfigError(
                f"BROWSER 仅支持 {supported}，当前值：{browser_name!r}"
            )

        auth_state = _read_env("AUTH_STATE_PATH") or "testdata/auth/storage_state.json"
        reports_dir = PROJECT_ROOT / "reports"

        return cls(
            project_root=PROJECT_ROOT,
            base_url=base_url,
            browser_name=browser_name,
            headless=_parse_bool("HEADLESS", default=False),
            action_timeout_ms=_parse_positive_int("ACTION_TIMEOUT_MS", 20_000),
            navigation_timeout_ms=_parse_positive_int("NAVIGATION_TIMEOUT_MS", 30_000),
            step_wait_ms=_parse_positive_int("STEP_WAIT_MS", 1_000),
            auth_state_path=_resolve_project_path(auth_state),
            login_data_path=PROJECT_ROOT / "testdata/auth/login.json",
            logs_dir=PROJECT_ROOT / "logs",
            reports_dir=reports_dir,
            allure_results_dir=reports_dir / "allure-results",
            allure_report_dir=reports_dir / "allure-report",
            screenshots_dir=reports_dir / "screenshots",
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the validated settings for this process."""

    return Settings.from_env()

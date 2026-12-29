"""Screenshot persistence and Allure attachment helpers."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

import allure
from loguru import logger
from playwright.sync_api import Page

_INVALID_FILENAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_WHITESPACE = re.compile(r"\s+")


def _safe_filename_part(test_name: str) -> str:
    name = _INVALID_FILENAME_CHARS.sub("_", test_name)
    name = _WHITESPACE.sub("_", name).strip(" ._")
    return (name or "test")[:120]


def save_screenshot(
    page: Page,
    test_name: str,
    screenshots_dir: Path,
    *,
    full_page: bool = True,
) -> Path:
    """Capture a PNG, save it below ``screenshots_dir`` and return its path."""

    screenshots_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    filename = f"{_safe_filename_part(test_name)}_{timestamp}.png"
    path = screenshots_dir / filename
    page.screenshot(path=str(path), full_page=full_page, type="png")
    logger.info("截图已保存：{}", path)
    return path


def attach_screenshot(path: Path, *, title: str = "失败截图") -> None:
    """Attach an existing PNG to the current Allure test result."""

    allure.attach.file(
        str(path),
        name=title,
        attachment_type=allure.attachment_type.PNG,
        extension="png",
    )


def capture_failure_evidence(
    page: Page,
    test_name: str,
    screenshots_dir: Path,
    *,
    title: str = "失败截图",
) -> Path | None:
    """Save and attach a failure screenshot without masking the original failure."""

    try:
        path = save_screenshot(page, test_name, screenshots_dir)
    except Exception as exc:
        logger.warning("保存失败截图失败（不会覆盖原始错误）：{}", exc)
        return None

    try:
        attach_screenshot(path, title=title)
    except Exception as exc:
        logger.warning("附加失败截图到 Allure 失败（不会覆盖原始错误）：{}", exc)

    return path

"""Loguru setup shared by tests, fixtures and helpers."""

from __future__ import annotations

import os
import sys
from datetime import datetime
from pathlib import Path

from loguru import logger

_LOG_FILE: Path | None = None

_CONSOLE_FORMAT = (
    "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
    "<level>{level: <8}</level> | "
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
    "<level>{message}</level>"
)
_FILE_FORMAT = (
    "{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | "
    "{name}:{function}:{line} - {message}"
)


def configure_logging(logs_dir: Path) -> Path:
    """Configure console and file logging once and return the current log file."""

    global _LOG_FILE

    if _LOG_FILE is not None:
        return _LOG_FILE

    logs_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    log_file = logs_dir / f"run_{timestamp}_{os.getpid()}.log"

    logger.remove()
    logger.add(
        sys.stderr,
        level="INFO",
        format=_CONSOLE_FORMAT,
        backtrace=False,
        diagnose=False,
    )
    logger.add(
        log_file,
        level="DEBUG",
        format=_FILE_FORMAT,
        encoding="utf-8",
        rotation="10 MB",
        retention="14 days",
        backtrace=False,
        diagnose=False,
    )
    _LOG_FILE = log_file
    return log_file

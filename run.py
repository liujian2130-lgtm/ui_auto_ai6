"""Run the test suite and build the Allure HTML report."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from common.config import ConfigError, Settings, get_settings


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "运行 pytest，并在测试完成后用 Allure CLI 生成 HTML 报告。"
            "未识别的参数会原样传给 pytest。"
        )
    )
    parser.add_argument(
        "--no-report",
        action="store_true",
        help="只运行 pytest，不生成 Allure HTML 报告。",
    )
    return parser


def _run_pytest(settings: Settings, pytest_args: list[str]) -> int:
    command = [sys.executable, "-m", "pytest", *pytest_args]
    print(f"[run] 工作目录：{settings.project_root}")
    print("[run] 开始执行 pytest ...")
    try:
        completed = subprocess.run(command, cwd=settings.project_root)
    except KeyboardInterrupt:
        print("\n[run] 测试执行被中断。", file=sys.stderr)
        return 130
    return completed.returncode


def _has_allure_results(results_dir: Path) -> bool:
    return results_dir.is_dir() and any(results_dir.glob("*-result.json"))


def _generate_allure_report(settings: Settings, pytest_exit: int) -> int:
    results_dir = settings.allure_results_dir
    report_dir = settings.allure_report_dir

    if not _has_allure_results(results_dir):
        print(
            f"[run] 未发现 Allure 原始结果，跳过报告生成：{results_dir}",
            file=sys.stderr,
        )
        return pytest_exit

    allure_executable = shutil.which("allure")
    if allure_executable is None:
        print(
            "[run] 未找到 Allure CLI，无法生成 HTML 报告。原始结果已保留："
            f"{results_dir}\n"
            "[run] 请安装 Java 和 Allure CLI，确认 `allure --version` 可用后重试；"
            "若只需执行测试，请使用 `python run.py --no-report`。",
            file=sys.stderr,
        )
        return pytest_exit if pytest_exit != 0 else 2

    command = [
        allure_executable,
        "generate",
        str(results_dir),
        "-o",
        str(report_dir),
        "--clean",
    ]
    print(f"[run] 生成 Allure 报告：{report_dir}")
    try:
        completed = subprocess.run(command, cwd=settings.project_root)
    except KeyboardInterrupt:
        print("\n[run] 报告生成被中断，原始结果仍保留。", file=sys.stderr)
        return 130

    if completed.returncode != 0:
        print(
            f"[run] Allure 报告生成失败（退出码 {completed.returncode}）。"
            f"原始结果保留在：{results_dir}",
            file=sys.stderr,
        )
        return pytest_exit if pytest_exit != 0 else 2

    print(f"[run] 测试退出码：{pytest_exit}")
    print(f"[run] 报告已生成：{report_dir}")
    print(f'[run] 查看报告：allure open "{report_dir}"')
    print("[run] 未安装 Allure CLI 时，也可以双击项目根目录的 view_report.cmd。")
    return pytest_exit


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    options, pytest_args = parser.parse_known_args(argv)

    try:
        settings = get_settings()
    except ConfigError as exc:
        print(f"[run] 环境配置错误：{exc}", file=sys.stderr)
        return 2

    if any(
        arg == "--alluredir" or arg.startswith("--alluredir=")
        for arg in pytest_args
    ):
        print(
            "[run] 请勿覆盖 --alluredir，Runner 固定从项目配置的 Allure 结果目录"
            "生成报告。如需自定义结果目录，请直接运行 pytest。",
            file=sys.stderr,
        )
        return 2

    pytest_exit = _run_pytest(settings, pytest_args)
    if options.no_report:
        return pytest_exit
    return _generate_allure_report(settings, pytest_exit)


if __name__ == "__main__":
    raise SystemExit(main())

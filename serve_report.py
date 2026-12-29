"""Serve the generated Allure HTML report over a loopback HTTP server."""

from __future__ import annotations

import argparse
import functools
import http.server
import sys
import webbrowser
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_REPORT_DIR = PROJECT_ROOT / "reports" / "allure-report"
DEFAULT_PORT = 8765


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Static-file handler without per-request console noise."""

    def log_message(self, format: str, *args: object) -> None:
        return


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="通过本机 HTTP 地址查看已生成的 Allure HTML 报告。"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"首选端口，默认 {DEFAULT_PORT}；端口被占用时自动改用系统分配的端口。",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="只启动服务，不自动打开浏览器。",
    )
    return parser


def _serve(report_dir: Path, preferred_port: int, open_browser: bool) -> int:
    if not (report_dir / "index.html").is_file():
        print(
            f"未找到 Allure 报告：{report_dir}\\index.html\n"
            "请先执行 `.venv\\Scripts\\python.exe run.py` 生成报告。",
            file=sys.stderr,
        )
        return 1

    handler = functools.partial(_QuietHandler, directory=str(report_dir))

    def bind(port: int) -> http.server.ThreadingHTTPServer:
        return http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)

    try:
        server = bind(preferred_port)
    except OSError as exc:
        if preferred_port == 0:
            print(f"无法启动本机报告服务：{exc}", file=sys.stderr)
            return 1
        print(f"端口 {preferred_port} 不可用（{exc}），改用系统分配的端口。")
        try:
            server = bind(0)
        except OSError as fallback_exc:
            print(f"无法启动本机报告服务：{fallback_exc}", file=sys.stderr)
            return 1

    port = int(server.server_address[1])
    url = f"http://127.0.0.1:{port}/"
    print(f"Allure 报告地址：{url}")
    print("服务正在运行，此窗口需要保持打开。请到浏览器访问上面的地址。")
    print(
        "如果浏览器没有自动弹出，请手动复制地址到浏览器打开。\n"
        "按 Ctrl+C 停止，或直接关闭此窗口。",
        flush=True,
    )

    if open_browser and not webbrowser.open(url):
        print("未能自动打开浏览器，请手动访问上面的地址。", file=sys.stderr)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n报告服务已停止。")
    finally:
        server.server_close()
    return 0


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    return _serve(DEFAULT_REPORT_DIR, args.port, not args.no_browser)


if __name__ == "__main__":
    raise SystemExit(main())

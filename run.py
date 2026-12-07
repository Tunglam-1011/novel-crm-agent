"""Local server launcher for Novel CRM Agent (Phase 1)."""

from __future__ import annotations

import argparse
import json
import os
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from typing import Sequence

import uvicorn
from dotenv import load_dotenv


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse CLI flags for launching the local FastAPI server."""
    parser = argparse.ArgumentParser(description="Launch the local Novel CRM Agent web server.")
    parser.add_argument(
        "--open",
        action="store_true",
        help="Automatically open the default browser after the server is ready.",
    )
    parser.add_argument(
        "--no-reload",
        action="store_true",
        help="Disable Uvicorn auto-reload (recommended for one-click launcher scripts).",
    )
    parser.add_argument(
        "--host",
        default=os.getenv("APP_HOST", "127.0.0.1"),
        help="Bind host address (defaults to APP_HOST or 127.0.0.1).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.getenv("APP_PORT", "8000")),
        help="Bind port number (defaults to APP_PORT or 8000).",
    )
    return parser.parse_args(argv)


def build_browser_url(host: str, port: int) -> str:
    """Normalize bind hosts like 0.0.0.0 or :: into a local browser URL."""
    cleaned = (host or "").strip()
    open_host = "127.0.0.1" if cleaned in {"", "0.0.0.0", "::", "[::]"} else cleaned
    return f"http://{open_host}:{port}/"


def is_server_ready(base_url: str, timeout: float = 0.8) -> bool:
    """Check whether /api/health returns a valid Novel CRM Agent health payload."""
    health_url = f"{base_url.rstrip('/')}/api/health"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    request = urllib.request.Request(health_url, method="GET")
    try:
        with opener.open(request, timeout=timeout) as response:
            if getattr(response, "status", None) != 200:
                return False
            data = json.loads(response.read().decode("utf-8"))
    except (OSError, ValueError, urllib.error.URLError, TimeoutError):
        return False
    return isinstance(data, dict) and data.get("status") == "ok" and "llm_configured" in data


def wait_and_open_browser(
    base_url: str,
    stop_event: threading.Event,
    max_wait: float = 15.0,
    interval: float = 0.25,
) -> bool:
    """Poll /api/health until the server is up, then open the browser once."""
    target_url = f"{base_url.rstrip('/')}/"
    deadline = time.monotonic() + max_wait
    while not stop_event.is_set() and time.monotonic() < deadline:
        if is_server_ready(base_url):
            webbrowser.open(target_url)
            return True
        stop_event.wait(interval)
    return False


def main(argv: Sequence[str] | None = None) -> int:
    """Load environment configuration, optionally open the browser, and run Uvicorn."""
    load_dotenv()
    args = parse_args(argv)
    browser_url = build_browser_url(args.host, args.port)
    stop_event = threading.Event()

    if args.open and is_server_ready(browser_url, timeout=0.6):
        print(f"检测到本地服务已在 {browser_url} 运行，正在直接打开浏览器...")
        webbrowser.open(browser_url)
        return 0

    if args.open:
        thread = threading.Thread(
            target=wait_and_open_browser,
            args=(browser_url, stop_event),
            daemon=True,
        )
        thread.start()

    try:
        uvicorn.run(
            "backend.main:app",
            host=args.host,
            port=args.port,
            reload=not args.no_reload,
        )
    finally:
        stop_event.set()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

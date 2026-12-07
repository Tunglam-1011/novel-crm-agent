"""Unit tests for run.py launcher helpers and start.bat packaging."""

from __future__ import annotations

import json
import socket
import urllib.error
from pathlib import Path
from unittest.mock import patch

import run

ROOT_DIR = Path(__file__).resolve().parent.parent
START_BAT = ROOT_DIR / "start.bat"


class _FakeResponse:
    def __init__(self, status: int, payload: object) -> None:
        self.status = status
        self._body = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> _FakeResponse:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


def _get_unused_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def test_build_browser_url_normalizes_wildcard_hosts() -> None:
    assert run.build_browser_url("127.0.0.1", 8000) == "http://127.0.0.1:8000/"
    assert run.build_browser_url("0.0.0.0", 8010) == "http://127.0.0.1:8010/"
    assert run.build_browser_url("::", 9000) == "http://127.0.0.1:9000/"
    assert run.build_browser_url("[::]", 9001) == "http://127.0.0.1:9001/"
    assert run.build_browser_url("", 8080) == "http://127.0.0.1:8080/"
    assert run.build_browser_url("localhost", 8000) == "http://localhost:8000/"


def test_parse_args_defaults_and_flags(monkeypatch) -> None:
    monkeypatch.delenv("APP_HOST", raising=False)
    monkeypatch.delenv("APP_PORT", raising=False)

    defaults = run.parse_args([])
    assert defaults.open is False
    assert defaults.no_reload is False
    assert defaults.host == "127.0.0.1"
    assert defaults.port == 8000

    custom = run.parse_args(["--open", "--no-reload", "--host", "0.0.0.0", "--port", "8010"])
    assert custom.open is True
    assert custom.no_reload is True
    assert custom.host == "0.0.0.0"
    assert custom.port == 8010


def test_is_server_ready_validates_health_payload() -> None:
    class _FakeOpener:
        def __init__(self, response_factory) -> None:
            self._factory = response_factory

        def open(self, request, timeout=0.8):
            return self._factory()

    with patch("run.urllib.request.build_opener", return_value=_FakeOpener(lambda: _FakeResponse(200, {"status": "ok", "llm_configured": False}))):
        assert run.is_server_ready("http://127.0.0.1:8000") is True

    with patch("run.urllib.request.build_opener", return_value=_FakeOpener(lambda: _FakeResponse(200, {"status": "other"}))):
        assert run.is_server_ready("http://127.0.0.1:8000") is False

    def _raise_url_error():
        raise urllib.error.URLError("connection refused")

    with patch("run.urllib.request.build_opener", return_value=_FakeOpener(_raise_url_error)):
        assert run.is_server_ready("http://127.0.0.1:8000") is False

    unused_port = _get_unused_port()
    assert run.is_server_ready(f"http://127.0.0.1:{unused_port}", timeout=0.3) is False


def test_start_bat_encoding_line_endings_and_commands() -> None:
    assert START_BAT.exists(), "start.bat must exist in repository root"
    raw = START_BAT.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf"), "start.bat must not contain UTF-8 BOM"
    assert b"\r\n" in raw, "start.bat must use CRLF line endings"
    assert b"\n" not in raw.replace(b"\r\n", b""), "start.bat must not contain bare LF line endings"

    text = raw.decode("utf-8")
    assert "chcp 65001" in text
    assert 'cd /d "%~dp0"' in text
    assert "run.py --open --no-reload" in text

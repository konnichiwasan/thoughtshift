"""Tests for URL verification.

We do not hit the network in tests — `verify_url` is exercised with
placeholder URLs (which short-circuit to a failure result) and with a
monkeypatched `urlopen` for the success path. The frontmatter-rewrite
helper is exercised on real on-disk files.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest

from thoughtshift.verify import (
    VerificationResult,
    verify_url,
    write_back_verification,
)


def _result(ok: bool, status: int | None = 200, error: str | None = None) -> VerificationResult:
    return VerificationResult(
        url="https://example.test/x",
        ok=ok,
        status=status,
        error=error,
        when=datetime(2024, 1, 1, tzinfo=timezone.utc),
    )


def test_placeholder_url_short_circuits() -> None:
    result = verify_url("https://example.org/anything")
    assert result.ok is False
    assert result.error == "placeholder URL"
    assert result.status is None


def test_empty_url_is_failure() -> None:
    result = verify_url("")
    assert result.ok is False
    assert result.error == "no URL"


def test_unknown_placeholder_is_failure() -> None:
    result = verify_url("<unknown — verify before saving>")
    assert result.ok is False


def test_to_frontmatter_value_ok() -> None:
    r = _result(ok=True, status=200)
    assert r.to_frontmatter_value().startswith("verified ")
    assert "(HTTP 200)" in r.to_frontmatter_value()


def test_to_frontmatter_value_http_failure() -> None:
    r = _result(ok=False, status=404)
    assert r.to_frontmatter_value().startswith("FAILED ")
    assert "(HTTP 404)" in r.to_frontmatter_value()


def test_to_frontmatter_value_connection_failure() -> None:
    r = _result(ok=False, status=None, error="Name or service not known")
    val = r.to_frontmatter_value()
    assert val.startswith("FAILED ")
    assert "Name or service not known" in val


def test_write_back_inserts_new_field(tmp_path: Path) -> None:
    f = tmp_path / "pick.md"
    f.write_text(
        dedent(
            """\
            ---
            type: daily-read
            date: 2024-01-15
            title: Example
            url: https://example.org/x
            ---

            # body
            """
        ),
        encoding="utf-8",
    )
    write_back_verification(f, _result(ok=True, status=200))
    text = f.read_text(encoding="utf-8")
    assert "url_verified: verified 2024-01-01" in text
    assert "(HTTP 200)" in text
    # body must be preserved exactly.
    assert "# body" in text


def test_write_back_replaces_existing_field(tmp_path: Path) -> None:
    f = tmp_path / "pick.md"
    f.write_text(
        dedent(
            """\
            ---
            type: daily-read
            date: 2024-01-15
            title: Example
            url: https://example.org/x
            url_verified: FAILED 2024-01-01 (HTTP 404)
            ---

            # body
            """
        ),
        encoding="utf-8",
    )
    write_back_verification(f, _result(ok=True, status=200))
    text = f.read_text(encoding="utf-8")
    # The old FAILED line must be gone; only one url_verified line should remain.
    assert text.count("url_verified:") == 1
    assert "(HTTP 200)" in text
    assert "(HTTP 404)" not in text


def test_write_back_is_noop_on_missing_frontmatter(tmp_path: Path) -> None:
    f = tmp_path / "plain.md"
    f.write_text("no frontmatter here\n", encoding="utf-8")
    write_back_verification(f, _result(ok=True, status=200))
    # File should be untouched.
    assert f.read_text(encoding="utf-8") == "no frontmatter here\n"


def test_verify_url_handles_urlerror(monkeypatch: pytest.MonkeyPatch) -> None:
    from urllib.error import URLError

    def fake_urlopen(*args: Any, **kwargs: Any) -> Any:
        raise URLError("nodename nor servname provided")

    monkeypatch.setattr("thoughtshift.verify.urlopen", fake_urlopen)
    result = verify_url("https://nonexistent.test/foo")
    assert result.ok is False
    assert result.status is None
    assert "nodename" in (result.error or "")


def test_verify_url_success(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeResponse:
        def __enter__(self) -> "FakeResponse":
            return self

        def __exit__(self, *exc: Any) -> None:
            return None

        def getcode(self) -> int:
            return 200

    def fake_urlopen(*args: Any, **kwargs: Any) -> FakeResponse:
        return FakeResponse()

    monkeypatch.setattr("thoughtshift.verify.urlopen", fake_urlopen)
    result = verify_url("https://real-looking.test/post")
    assert result.ok is True
    assert result.status == 200

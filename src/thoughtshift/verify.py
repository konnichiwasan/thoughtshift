"""URL reachability verification for daily-read picks.

The LLM-driven recommender can — and will — hallucinate URLs that look
plausible but don't resolve. We do not trust the recommender to
self-verify. Instead, after every pick is added to the vault, the CLI
follows up with an actual HEAD request (falling back to GET) and writes
the outcome into the daily file's frontmatter as ``url_verified``.

This module is small on purpose: one entry point, ``verify_url``, plus a
helper to write the result back to the file. The CLI wires it up.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

USER_AGENT = "thoughtshift/0.1 (+https://github.com/konnichiwasan/thoughtshift)"
TIMEOUT_SECONDS = 10.0
PLACEHOLDER_HOSTS = ("example.org", "example.com", "localhost")


@dataclass(frozen=True)
class VerificationResult:
    """Outcome of probing one URL."""

    url: str
    ok: bool
    status: Optional[int]
    error: Optional[str]
    when: datetime

    def to_frontmatter_value(self) -> str:
        ts = self.when.isoformat(timespec="seconds")
        if self.ok:
            return f"verified {ts} (HTTP {self.status})"
        if self.status is not None:
            return f"FAILED {ts} (HTTP {self.status})"
        return f"FAILED {ts} ({self.error or 'unknown'})"


def verify_url(url: str, *, timeout: float = TIMEOUT_SECONDS) -> VerificationResult:
    """Try to reach a URL. HEAD first, fall back to GET on 403/405/501.

    Returns a VerificationResult. Never raises. Placeholder URLs
    (``example.org`` / ``example.com`` / ``localhost``) are short-circuited
    to ``ok=False`` so test fixtures and templates don't hit the network.
    """
    now = datetime.now(timezone.utc)
    if not url or url.startswith("<"):
        return VerificationResult(url, False, None, "no URL", now)
    if any(host in url for host in PLACEHOLDER_HOSTS):
        return VerificationResult(url, False, None, "placeholder URL", now)

    for method in ("HEAD", "GET"):
        try:
            req = Request(url, method=method, headers={"User-Agent": USER_AGENT})
            with urlopen(req, timeout=timeout) as resp:
                code = resp.getcode()
                if 200 <= code < 400:
                    return VerificationResult(url, True, code, None, now)
                if method == "GET":
                    return VerificationResult(url, False, code, None, now)
        except HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 501):
                continue
            return VerificationResult(url, False, e.code, str(e), now)
        except URLError as e:
            return VerificationResult(url, False, None, str(e.reason), now)
        except TimeoutError:
            return VerificationResult(url, False, None, "timeout", now)
        except Exception as e:  # noqa: BLE001
            return VerificationResult(url, False, None, type(e).__name__, now)
    return VerificationResult(url, False, None, "exhausted methods", now)


def write_back_verification(path: Path, result: VerificationResult) -> None:
    """Set or replace the ``url_verified:`` line in the file's frontmatter."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return
    end = text.find("\n---\n", 4)
    if end < 0:
        return
    fm_block = text[4:end]
    body = text[end + 5 :]
    new_lines: list[str] = []
    found = False
    new_value = result.to_frontmatter_value()
    for line in fm_block.splitlines():
        if line.startswith("url_verified:"):
            new_lines.append(f"url_verified: {new_value}")
            found = True
        else:
            new_lines.append(line)
    if not found:
        new_lines.append(f"url_verified: {new_value}")
    new_text = "---\n" + "\n".join(new_lines) + "\n---\n" + body
    path.write_text(new_text, encoding="utf-8")

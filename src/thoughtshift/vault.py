"""Read a thoughtshift vault and build a ledger of recent picks.

The vault is just a directory. The CLI looks for `daily-reads/` (a folder
of one-file-per-pick markdown) and `preferences.md` (the onboarding output).
No database — the vault IS the state.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Optional

import yaml

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.DOTALL)
SECTION_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)


@dataclass(frozen=True)
class DailyRead:
    """One pick. Parsed from a single markdown file in daily-reads/."""

    path: Path
    date: date
    title: str
    author: str
    publication: str
    url: str
    difficulty: Optional[str]
    read_time_min: Optional[int]
    status: str
    rating: Optional[int]
    tags: tuple[str, ...]
    url_verified: Optional[str]
    pitch: str
    reaction: str
    notes: str
    signal: str

    @classmethod
    def from_file(cls, path: Path) -> Optional["DailyRead"]:
        text = path.read_text(encoding="utf-8")
        m = FRONTMATTER_RE.match(text)
        if not m:
            return None
        try:
            fm = yaml.safe_load(m.group(1)) or {}
        except yaml.YAMLError:
            return None
        if not isinstance(fm, dict) or fm.get("type") != "daily-read":
            return None
        body = m.group(2)
        sections = _split_sections(body)
        d = fm.get("date")
        if isinstance(d, str):
            try:
                d = date.fromisoformat(d)
            except ValueError:
                return None
        if not isinstance(d, date):
            return None
        return cls(
            path=path,
            date=d,
            title=str(fm.get("title", "")),
            author=str(fm.get("author", "")),
            publication=str(fm.get("publication", "")),
            url=str(fm.get("url", "")),
            difficulty=fm.get("difficulty"),
            read_time_min=fm.get("read_time_min"),
            status=str(fm.get("status", "unread")),
            rating=fm.get("rating") if isinstance(fm.get("rating"), int) else None,
            tags=tuple(fm.get("tags") or ()),
            url_verified=(str(fm["url_verified"]) if fm.get("url_verified") else None),
            pitch=sections.get("Pitch", "").strip(),
            reaction=sections.get("Reaction", "").strip(),
            notes=sections.get("Notes", "").strip(),
            signal=sections.get("Signal for next pick", "").strip(),
        )

    @property
    def is_rated(self) -> bool:
        """True if the reader has finished the piece AND given it a rating."""
        return self.rating is not None and self.status != "unread"


def _split_sections(body: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    matches = list(SECTION_RE.finditer(body))
    for i, m in enumerate(matches):
        header = m.group(1).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        sections[header] = body[start:end].strip()
    return sections


def read_vault(vault_path: Path) -> list[DailyRead]:
    """Walk daily-reads/ and return every valid DailyRead, sorted by date."""
    folder = Path(vault_path) / "daily-reads"
    if not folder.is_dir():
        return []
    reads: list[DailyRead] = []
    for p in sorted(folder.glob("*.md")):
        if p.name.startswith("EXAMPLE-") or p.name == "README.md":
            continue
        read = DailyRead.from_file(p)
        if read is not None:
            reads.append(read)
    reads.sort(key=lambda r: r.date)
    return reads


def recent_picks(
    reads: list[DailyRead], as_of: date, window_days: int = 30
) -> list[DailyRead]:
    """Return picks within the diversity window ending at `as_of`."""
    cutoff = as_of - timedelta(days=window_days)
    return [r for r in reads if cutoff <= r.date <= as_of]


def find_vault(start: Optional[Path] = None) -> Optional[Path]:
    """Walk up from `start` (or cwd) looking for a directory containing daily-reads/."""
    cur = (Path(start) if start else Path.cwd()).resolve()
    for p in [cur, *cur.parents]:
        if (p / "daily-reads").is_dir():
            return p
    return None

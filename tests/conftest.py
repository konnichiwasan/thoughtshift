"""Shared pytest fixtures: a synthetic vault built from inline markdown."""
from __future__ import annotations

from datetime import date
from pathlib import Path
from textwrap import dedent

import pytest


def _write_pick(
    folder: Path,
    *,
    pick_date: date,
    author: str,
    title: str,
    publication: str,
    url: str,
    rating: int | None = None,
    status: str = "unread",
    reaction: str = "",
    signal: str = "",
    difficulty: str = "medium",
    read_time_min: int = 20,
    tags: tuple[str, ...] = (),
) -> Path:
    slug = author.lower().replace(" ", "-") + "-" + title.lower().replace(" ", "-")[:30]
    path = folder / f"{pick_date.isoformat()}-{slug}.md"
    rating_line = f"rating: {rating}" if rating is not None else "rating:"
    tags_yaml = "[" + ", ".join(tags) + "]"
    content = dedent(
        f"""\
        ---
        type: daily-read
        date: {pick_date.isoformat()}
        title: "{title}"
        author: {author}
        publication: {publication}
        url: {url}
        difficulty: {difficulty}
        read_time_min: {read_time_min}
        status: {status}
        {rating_line}
        tags: {tags_yaml}
        ---

        # {title}

        ## Pitch

        Synthetic pitch for testing.

        ## Reaction

        {reaction}

        ## Notes



        ## Signal for next pick

        {signal}
        """
    )
    path.write_text(content, encoding="utf-8")
    return path


@pytest.fixture
def synthetic_vault(tmp_path: Path) -> Path:
    """A vault with 5 picks across 30 days, 3 rated and 2 unread.

    Mix mirrors a realistic ledger: two 5-star foundational picks, one
    3-star recent pick, and two unread recents to exercise the 'no rating'
    code paths.
    """
    vault = tmp_path / "vault"
    vault.mkdir()
    reads_dir = vault / "daily-reads"
    reads_dir.mkdir()

    _write_pick(
        reads_dir,
        pick_date=date(2024, 1, 1),
        author="George Polya",
        title="How to Solve It",
        publication="Princeton University Press",
        url="https://example.org/polya",
        rating=5,
        status="read",
        reaction="Clearest piece this month.",
        signal="More foundational primers like this.",
        tags=("problem-solving",),
    )
    _write_pick(
        reads_dir,
        pick_date=date(2024, 1, 5),
        author="Fred Brooks",
        title="No Silver Bullet",
        publication="IFIP",
        url="https://example.org/brooks-nsb",
        rating=5,
        status="read",
        reaction="Changed how I plan complex work.",
        signal="More craft-of-engineering pieces.",
        tags=("software-engineering", "craft"),
    )
    _write_pick(
        reads_dir,
        pick_date=date(2024, 1, 12),
        author="Test Author",
        title="A Recent Survey",
        publication="Test Publication",
        url="https://example.org/recent-survey",
        rating=2,
        status="read",
        reaction="Did not connect.",
        signal="Less macro-survey.",
        tags=("history",),
    )
    _write_pick(
        reads_dir,
        pick_date=date(2024, 1, 15),
        author="Unread Author A",
        title="An Unread Pick",
        publication="Pub A",
        url="https://example.org/unread-a",
        tags=("misc",),
    )
    _write_pick(
        reads_dir,
        pick_date=date(2024, 1, 20),
        author="Unread Author B",
        title="Another Unread Pick",
        publication="Pub B",
        url="https://example.org/unread-b",
        tags=("misc",),
    )

    (vault / "preferences.md").write_text(
        "# Reading preferences\n\nSynthetic preferences for tests.\n",
        encoding="utf-8",
    )
    return vault

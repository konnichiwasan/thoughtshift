"""Tests for vault parsing and the diversity ledger."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from thoughtshift.vault import DailyRead, find_vault, read_vault, recent_picks


def test_read_vault_parses_all_picks(synthetic_vault: Path) -> None:
    reads = read_vault(synthetic_vault)
    assert len(reads) == 5
    # Sorted by date ascending.
    assert reads[0].date < reads[-1].date


def test_is_rated_excludes_unread_and_unrated(synthetic_vault: Path) -> None:
    reads = read_vault(synthetic_vault)
    rated = [r for r in reads if r.is_rated]
    assert len(rated) == 3
    assert all(r.rating is not None for r in rated)
    assert all(r.status == "read" for r in rated)


def test_recent_picks_filters_by_window(synthetic_vault: Path) -> None:
    reads = read_vault(synthetic_vault)
    # 30-day window ending Jan 21 covers all five picks.
    full = recent_picks(reads, as_of=date(2024, 1, 21), window_days=30)
    assert len(full) == 5

    # 10-day window ending Jan 21 drops the two Jan 1/5 picks.
    narrow = recent_picks(reads, as_of=date(2024, 1, 21), window_days=10)
    assert len(narrow) == 3
    assert all(r.date >= date(2024, 1, 11) for r in narrow)


def test_find_vault_walks_upward(synthetic_vault: Path) -> None:
    inside = synthetic_vault / "daily-reads"
    assert find_vault(inside) == synthetic_vault.resolve()


def test_find_vault_returns_none_when_absent(tmp_path: Path) -> None:
    assert find_vault(tmp_path) is None


def test_example_files_are_skipped(synthetic_vault: Path) -> None:
    # Drop a confounding EXAMPLE- file; vault loader should ignore it.
    sentinel = synthetic_vault / "daily-reads" / "EXAMPLE-2024-01-01-author-title.md"
    sentinel.write_text(
        "---\ntype: daily-read\ndate: 2024-01-01\ntitle: ex\nauthor: ex\n"
        "publication: ex\nurl: ex\nstatus: read\nrating: 5\n---\n# ex\n",
        encoding="utf-8",
    )
    reads = read_vault(synthetic_vault)
    assert all(not r.path.name.startswith("EXAMPLE-") for r in reads)


def test_corrupt_file_returns_none(tmp_path: Path) -> None:
    bad = tmp_path / "bad.md"
    bad.write_text("not a real frontmatter file at all\n", encoding="utf-8")
    assert DailyRead.from_file(bad) is None

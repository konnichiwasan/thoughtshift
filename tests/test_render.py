"""Tests for prompt rendering."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from thoughtshift.render import (
    build_ratings_table,
    load_prompt,
    render_recommender,
    render_scan,
)
from thoughtshift.vault import read_vault


def test_load_prompt_returns_text() -> None:
    text = load_prompt("recommender")
    assert "Primary objective" in text
    assert "{{preferences}}" in text  # placeholder present in raw template


def test_load_prompt_unknown_raises() -> None:
    try:
        load_prompt("does-not-exist")
    except FileNotFoundError:
        return
    raise AssertionError("expected FileNotFoundError")


def test_build_ratings_table_high_to_low(synthetic_vault: Path) -> None:
    reads = read_vault(synthetic_vault)
    table = build_ratings_table(reads)
    # Two 5-star picks should appear before the 2-star pick in the table body.
    meadows_idx = table.index("Meadows")
    hamming_idx = table.index("Hamming")
    survey_idx = table.index("A Recent Survey")
    assert meadows_idx < survey_idx
    assert hamming_idx < survey_idx
    # Unrated picks should NOT appear.
    assert "Unread Author A" not in table


def test_build_ratings_table_empty() -> None:
    assert "no ratings yet" in build_ratings_table([])


def test_render_recommender_fills_placeholders(synthetic_vault: Path) -> None:
    reads = read_vault(synthetic_vault)
    prefs = (synthetic_vault / "preferences.md").read_text()
    out = render_recommender(reads, prefs, as_of=date(2024, 1, 21))

    # No raw placeholders should remain.
    for placeholder in (
        "{{preferences}}",
        "{{ratings_table}}",
        "{{recent_picks_30d}}",
        "{{recent_signals}}",
        "{{today}}",
    ):
        assert placeholder not in out, f"unfilled: {placeholder}"

    # The ledger should mention all 5 recent picks.
    for author in ("Meadows", "Hamming", "Test Author", "Unread Author A", "Unread Author B"):
        assert author in out


def test_render_scan_fills_placeholders(synthetic_vault: Path) -> None:
    reads = read_vault(synthetic_vault)
    prefs = (synthetic_vault / "preferences.md").read_text()
    out = render_scan(reads, prefs, current_rules_text="placeholder-rules")
    for placeholder in (
        "{{ratings_table}}",
        "{{current_recommender_rules}}",
        "{{preferences}}",
    ):
        assert placeholder not in out
    assert "placeholder-rules" in out


def test_render_recommender_handles_empty_vault(tmp_path: Path) -> None:
    vault = tmp_path / "empty"
    vault.mkdir()
    (vault / "daily-reads").mkdir()
    out = render_recommender([], preferences_text="", as_of=date(2024, 1, 21))
    assert "no ratings yet" in out
    assert "no preferences" in out
    assert "no picks" in out

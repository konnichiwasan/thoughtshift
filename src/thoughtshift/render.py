"""Render prompt templates with current vault state.

The prompts live in `prompts/` at the repo root (dev) or in
`thoughtshift/_data/prompts/` (installed wheel). We try both locations
so the CLI works in either layout.
"""
from __future__ import annotations

from datetime import date as date_cls
from pathlib import Path

from .vault import DailyRead, recent_picks


def _data_dir() -> Path:
    """Return the directory that contains prompts/ and templates/.

    Looks first inside the installed package (_data/), then falls back
    to the repo root for editable / dev installs.
    """
    pkg_data = Path(__file__).parent / "_data"
    if (pkg_data / "prompts").is_dir():
        return pkg_data
    # cli.py -> src/thoughtshift/render.py; repo root is parents[2]
    return Path(__file__).resolve().parents[2]


def load_prompt(name: str) -> str:
    """Read a prompt template by short name (e.g. 'recommender')."""
    base = _data_dir()
    path = base / "prompts" / f"{name}.md"
    if not path.exists():
        raise FileNotFoundError(f"Prompt {name!r} not found at {path}")
    return path.read_text(encoding="utf-8")


def load_template_dir() -> Path:
    """Return the templates/ directory used by `thoughtshift init`."""
    return _data_dir() / "templates"


def render_recommender(
    reads: list[DailyRead], preferences_text: str, as_of: date_cls
) -> str:
    template = load_prompt("recommender")
    return (
        template.replace("{{preferences}}", preferences_text.strip() or "<no preferences.md yet>")
        .replace("{{ratings_table}}", build_ratings_table(reads))
        .replace(
            "{{recent_picks_30d}}",
            _format_recent_picks(recent_picks(reads, as_of)),
        )
        .replace("{{recent_signals}}", _format_recent_signals(reads))
        .replace("{{today}}", as_of.isoformat())
    )


def render_scan(
    reads: list[DailyRead], preferences_text: str, current_rules_text: str
) -> str:
    template = load_prompt("scan")
    return (
        template.replace("{{ratings_table}}", build_ratings_table(reads))
        .replace(
            "{{current_recommender_rules}}",
            current_rules_text.strip() or "<no recommender override saved>",
        )
        .replace("{{preferences}}", preferences_text.strip() or "<no preferences.md yet>")
    )


def build_ratings_table(reads: list[DailyRead]) -> str:
    """Render rated reads as a markdown table, high rating first."""
    rated = [r for r in reads if r.is_rated and r.rating is not None]
    if not rated:
        return "<no ratings yet — fewer than one rated daily-read in the vault>"
    rated.sort(key=lambda r: (-(r.rating or 0), r.date))
    lines = [
        "| Rating | Date | Author | Title | Publication | Reaction | Signal |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rated:
        lines.append(
            f"| {r.rating} | {r.date} | {_cell(r.author)} | {_cell(r.title)} | "
            f"{_cell(r.publication)} | {_cell(r.reaction)} | {_cell(r.signal)} |"
        )
    return "\n".join(lines)


def _format_recent_picks(picks: list[DailyRead]) -> str:
    if not picks:
        return "<no picks in the last 30 days>"
    lines = []
    for r in sorted(picks, key=lambda r: r.date, reverse=True):
        lines.append(
            f"- {r.date}: {r.author} — {r.title} ({r.publication}) — {r.url}"
        )
    return "\n".join(lines)


def _format_recent_signals(reads: list[DailyRead], max_n: int = 5) -> str:
    with_signal = [r for r in reads if r.signal]
    with_signal.sort(key=lambda r: r.date, reverse=True)
    if not with_signal:
        return "<no signals yet>"
    parts = []
    for r in with_signal[:max_n]:
        rating = f"rating {r.rating}" if r.rating is not None else "no rating"
        parts.append(f"- {r.date} ({r.author}, {rating}):\n  {r.signal}")
    return "\n\n".join(parts)


def _cell(s: str, max_len: int = 80) -> str:
    """Truncate and escape pipe characters for a markdown table cell."""
    s = s.replace("|", "\\|").replace("\n", " ").strip()
    if not s:
        return "—"
    if len(s) <= max_len:
        return s
    return s[: max_len - 1] + "…"

"""thoughtshift CLI.

Five commands:
    init     scaffold a new vault
    onboard  print the onboarding prompt
    next     print the recommender prompt with current vault state
    scan     print the calibration prompt with the ratings table
    status   show the 30-day ledger and rating distribution

All prompt-printing commands write to stdout. Pipe into your LLM client
of choice, or copy-paste into a chat window. The CLI has no opinions about
which LLM you use.
"""
from __future__ import annotations

import shutil
from datetime import date as date_cls
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from .render import build_ratings_table, load_prompt, load_template_dir, render_recommender, render_scan
from .vault import find_vault, read_vault, recent_picks
from .verify import verify_url, write_back_verification

app = typer.Typer(
    name="thoughtshift",
    help="A feedback-loop reading recommender that learns what reorganizes how you think.",
    add_completion=False,
    no_args_is_help=True,
)
console = Console()


def _resolve_vault(vault: Optional[Path]) -> Path:
    if vault:
        return vault
    found = find_vault()
    if not found:
        console.print(
            "[red]No vault found.[/red] Pass --vault, run `thoughtshift init`, "
            "or cd into a directory that contains daily-reads/."
        )
        raise typer.Exit(code=1)
    return found


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


@app.command()
def init(
    path: Path = typer.Argument(
        Path.cwd(), help="Vault directory (created if missing)."
    ),
) -> None:
    """Scaffold a new vault: daily-reads/, log.md, preferences.md, .thoughtshift/."""
    path.mkdir(parents=True, exist_ok=True)
    templates_dir = load_template_dir()

    daily_reads = path / "daily-reads"
    daily_reads.mkdir(exist_ok=True)
    for src in (templates_dir / "daily-reads").glob("*"):
        dest = daily_reads / src.name
        if not dest.exists():
            shutil.copyfile(src, dest)

    for name in ("log.md", "preferences.md"):
        src = templates_dir / name
        dest = path / name
        if src.exists() and not dest.exists():
            shutil.copyfile(src, dest)

    config_dir = path / ".thoughtshift"
    config_dir.mkdir(exist_ok=True)
    recommender_local = config_dir / "recommender.md"
    if not recommender_local.exists():
        recommender_local.write_text(load_prompt("recommender"), encoding="utf-8")

    console.print(f"[green]Initialized vault at[/green] {path}")
    console.print("  daily-reads/")
    console.print("  log.md")
    console.print("  preferences.md")
    console.print("  .thoughtshift/recommender.md   [dim](your local copy of the recommender rules)[/dim]")
    console.print()
    console.print("[bold]Next:[/bold] `thoughtshift onboard` to capture your starting preferences.")


@app.command()
def onboard() -> None:
    """Print the onboarding prompt. Paste into your LLM; save its output as preferences.md."""
    typer.echo(load_prompt("onboarding"))


@app.command(name="next")
def next_(
    vault: Optional[Path] = typer.Option(
        None, "--vault", help="Vault path (auto-detected if omitted)."
    ),
    on: Optional[str] = typer.Option(
        None, "--on", help="As-of date in YYYY-MM-DD (default: today)."
    ),
) -> None:
    """Print the recommender prompt with current vault state filled in."""
    vault_path = _resolve_vault(vault)
    reads = read_vault(vault_path)
    as_of = date_cls.fromisoformat(on) if on else date_cls.today()
    prefs = _read_text(vault_path / "preferences.md")
    typer.echo(render_recommender(reads, prefs, as_of))


@app.command()
def scan(
    vault: Optional[Path] = typer.Option(
        None, "--vault", help="Vault path (auto-detected if omitted)."
    ),
) -> None:
    """Print the calibration prompt with the ratings table filled in."""
    vault_path = _resolve_vault(vault)
    reads = read_vault(vault_path)
    prefs = _read_text(vault_path / "preferences.md")
    current = _read_text(vault_path / ".thoughtshift" / "recommender.md") or load_prompt("recommender")
    typer.echo(render_scan(reads, prefs, current))


@app.command()
def status(
    vault: Optional[Path] = typer.Option(
        None, "--vault", help="Vault path (auto-detected if omitted)."
    ),
) -> None:
    """Show the 30-day diversity ledger and all-time rating distribution."""
    vault_path = _resolve_vault(vault)
    reads = read_vault(vault_path)
    if not reads:
        console.print("[yellow]No daily reads yet.[/yellow] Run `thoughtshift next` to render a pick prompt.")
        return

    recent = recent_picks(reads, date_cls.today())
    console.rule(f"[bold]Last 30 days[/bold]  ({len(recent)} picks)")
    table = Table(show_header=True, header_style="bold")
    table.add_column("Date")
    table.add_column("Author")
    table.add_column("Publication")
    table.add_column("Rating", justify="right")
    table.add_column("Status")
    table.add_column("URL")
    for r in sorted(recent, key=lambda r: r.date, reverse=True):
        if r.url_verified is None:
            url_cell = "[yellow]unchecked[/yellow]"
        elif r.url_verified.startswith("verified"):
            url_cell = "[green]ok[/green]"
        else:
            url_cell = "[red]FAILED[/red]"
        table.add_row(
            str(r.date),
            r.author,
            r.publication,
            str(r.rating) if r.rating is not None else "—",
            r.status,
            url_cell,
        )
    console.print(table)

    unchecked = sum(1 for r in recent if r.url_verified is None)
    failed = sum(1 for r in recent if r.url_verified and not r.url_verified.startswith("verified"))
    if unchecked or failed:
        console.print()
        if unchecked:
            console.print(f"[yellow]{unchecked} URL(s) unchecked.[/yellow] Run `thoughtshift verify`.")
        if failed:
            console.print(f"[red]{failed} URL(s) failed last verification.[/red] Re-pick or re-verify.")

    rated = [r for r in reads if r.is_rated and r.rating is not None]
    if rated:
        console.rule("[bold]Rating distribution (all-time)[/bold]")
        counts: dict[int, int] = {}
        for r in rated:
            counts[r.rating] = counts.get(r.rating, 0) + 1  # type: ignore[arg-type]
        for rating in sorted(counts.keys(), reverse=True):
            bar = "█" * counts[rating]
            console.print(f"  {rating}★ {bar} {counts[rating]}")


@app.command()
def verify(
    vault: Optional[Path] = typer.Option(
        None, "--vault", help="Vault path (auto-detected if omitted)."
    ),
    only_unchecked: bool = typer.Option(
        False, "--only-unchecked", help="Skip URLs that already have a recorded verification."
    ),
    since_days: int = typer.Option(
        30, "--since-days", help="Only verify picks added within this many days."
    ),
) -> None:
    """Probe each pick's URL and record the result in its frontmatter.

    Run this after the LLM produces a new daily file. Verification is the
    line of defense against hallucinated URLs — the recommender prompt asks
    the LLM to be careful, but this is the check that actually catches it.
    """
    from datetime import timedelta

    vault_path = _resolve_vault(vault)
    reads = read_vault(vault_path)
    cutoff = date_cls.today() - timedelta(days=since_days)
    reads = [r for r in reads if r.date >= cutoff]
    if only_unchecked:
        reads = [r for r in reads if r.url_verified is None]
    if not reads:
        console.print("[green]Nothing to verify.[/green]")
        return

    table = Table(show_header=True, header_style="bold")
    table.add_column("Date")
    table.add_column("Author")
    table.add_column("URL", overflow="fold")
    table.add_column("Result")

    ok = 0
    failed = 0
    for r in sorted(reads, key=lambda r: r.date):
        result = verify_url(r.url)
        write_back_verification(r.path, result)
        if result.ok:
            ok += 1
            result_cell = f"[green]OK {result.status}[/green]"
        else:
            failed += 1
            detail = str(result.status) if result.status is not None else (result.error or "?")
            result_cell = f"[red]FAIL {detail}[/red]"
        table.add_row(str(r.date), r.author, r.url, result_cell)
    console.print(table)
    console.print(f"\n[bold]{ok}[/bold] OK, [bold]{failed}[/bold] failed.")
    if failed:
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()

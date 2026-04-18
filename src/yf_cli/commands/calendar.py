import click
import yfinance as yf
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from yf_cli.formatters import print_error, print_json
from yf_cli.utils import normalize_ticker

console = Console()


@click.command()
@click.argument("ticker")
@click.option(
    "--output", "-o",
    type=click.Choice(["table", "json"], case_sensitive=False),
    default="table",
    show_default=True,
    help="Output format.",
)
def calendar(ticker: str, output: str) -> None:
    """Show earnings and event calendar for TICKER.

    \b
    Examples:
      yf calendar AAPL
      yf calendar MSFT --output json
    """
    sym = normalize_ticker(ticker)
    try:
        data = yf.Ticker(sym).get_calendar()
    except Exception as e:
        print_error(f"{sym}: {e}")
        return

    if not data:
        console.print(f"[yellow]No calendar data for {sym}.[/yellow]")
        return

    if output == "json":
        print_json(data)
        return

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Field", style="bold", width=26)
    table.add_column("Value")

    _DATE_FIELDS = {"Earnings Date", "Ex-Dividend Date", "Dividend Date"}

    for key, val in data.items():
        if val is None:
            continue
        if isinstance(val, list):
            # Earnings Date is often a list of [low, high] dates
            parts = [v.strftime("%Y-%m-%d") if hasattr(v, "strftime") else str(v) for v in val]
            display = " → ".join(parts) if len(parts) == 2 else ", ".join(parts)
        elif hasattr(val, "strftime"):
            display = val.strftime("%Y-%m-%d")
        elif isinstance(val, (int, float)):
            display = f"{val:,.4f}".rstrip("0").rstrip(".")
        else:
            display = str(val)
        table.add_row(str(key), display)

    console.print(Panel(
        table, title=f"[bold cyan]{sym} — Earnings Calendar[/bold cyan]", expand=False
    ))

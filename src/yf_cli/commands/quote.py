import click
import yfinance as yf
from rich.console import Console
from rich.table import Table

from yf_cli.formatters import print_error, print_json
from yf_cli.utils import normalize_tickers

console = Console()

_QUOTE_FIELDS = [
    ("symbol", "Symbol"),
    ("currency", "Currency"),
    ("last_price", "Price"),
    ("previous_close", "Prev Close"),
    ("open", "Open"),
    ("day_high", "Day High"),
    ("day_low", "Day Low"),
    ("volume", "Volume"),
    ("market_cap", "Market Cap"),
    ("fifty_day_average", "50D Avg"),
    ("two_hundred_day_average", "200D Avg"),
]


def _fetch_quote(ticker: str) -> dict:
    t = yf.Ticker(ticker)
    info = t.fast_info
    row = {"symbol": ticker}
    for attr, _ in _QUOTE_FIELDS[1:]:
        try:
            val = getattr(info, attr, None)
        except Exception:
            val = None
        row[attr] = val

    prev = row.get("previous_close") or 0
    price = row.get("last_price") or 0
    if prev:
        change = price - prev
        pct = (change / prev) * 100
        row["change"] = round(change, 4)
        row["change_pct"] = round(pct, 2)
    else:
        row["change"] = None
        row["change_pct"] = None

    return row


def _format_number(val) -> str:
    if val is None:
        return "—"
    if isinstance(val, float) and val > 1_000_000_000:
        return f"{val / 1_000_000_000:.2f}B"
    if isinstance(val, float) and val > 1_000_000:
        return f"{val / 1_000_000:.2f}M"
    if isinstance(val, (int, float)):
        return f"{val:,.4f}".rstrip("0").rstrip(".")
    return str(val)


def _change_style(change) -> str:
    if change is None:
        return "—"
    if change > 0:
        return f"[green]+{change:,.4f}[/green]"
    if change < 0:
        return f"[red]{change:,.4f}[/red]"
    return str(change)


def _pct_style(pct) -> str:
    if pct is None:
        return "—"
    if pct > 0:
        return f"[green]+{pct:.2f}%[/green]"
    if pct < 0:
        return f"[red]{pct:.2f}%[/red]"
    return f"{pct:.2f}%"


@click.command()
@click.argument("tickers", nargs=-1, required=True)
@click.option(
    "--output", "-o",
    type=click.Choice(["table", "json", "csv"], case_sensitive=False),
    default="table",
    show_default=True,
    help="Output format.",
)
def quote(tickers: tuple[str, ...], output: str) -> None:
    """Show real-time quote for one or more TICKERS.

    \b
    Examples:
      yf quote AAPL
      yf quote AAPL MSFT GOOGL
      yf quote TSLA --output json
    """
    symbols = normalize_tickers(tickers)
    rows = []
    for sym in symbols:
        try:
            rows.append(_fetch_quote(sym))
        except Exception as e:
            print_error(f"{sym}: {e}")

    if not rows:
        return

    if output == "json":
        print_json(rows)
        return

    if output == "csv":
        import csv
        import sys
        fieldnames = list(rows[0].keys()) if rows else []
        writer = csv.DictWriter(sys.stdout, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
        return

    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("Symbol", style="bold white")
    table.add_column("Price", justify="right")
    table.add_column("Change", justify="right")
    table.add_column("Chg %", justify="right")
    table.add_column("Open", justify="right")
    table.add_column("High", justify="right")
    table.add_column("Low", justify="right")
    table.add_column("Volume", justify="right")
    table.add_column("Mkt Cap", justify="right")

    for r in rows:
        table.add_row(
            r["symbol"],
            _format_number(r.get("last_price")),
            _change_style(r.get("change")),
            _pct_style(r.get("change_pct")),
            _format_number(r.get("open")),
            _format_number(r.get("day_high")),
            _format_number(r.get("day_low")),
            _format_number(r.get("volume")),
            _format_number(r.get("market_cap")),
        )

    console.print(table)

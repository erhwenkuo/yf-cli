import click
import pandas as pd
import yfinance as yf
from rich.console import Console
from rich.table import Table

from yf_cli.formatters import print_csv, print_error, print_json
from yf_cli.utils import normalize_ticker

console = Console()

_CHAIN_COLS = [
    ("strike", "Strike", "right"),
    ("lastPrice", "Last", "right"),
    ("bid", "Bid", "right"),
    ("ask", "Ask", "right"),
    ("change", "Change", "right"),
    ("percentChange", "Chg %", "right"),
    ("volume", "Volume", "right"),
    ("openInterest", "Open Int", "right"),
    ("impliedVolatility", "IV", "right"),
    ("inTheMoney", "ITM", "center"),
]


def _fmt_chain_val(col: str, val) -> str:
    if val != val or val is None:  # NaN
        return "—"
    if col == "inTheMoney":
        return "✓" if val else ""
    if col in ("volume", "openInterest"):
        try:
            return f"{int(val):,}"
        except (ValueError, TypeError):
            return str(val)
    if col == "percentChange":
        try:
            return f"{float(val):.2f}%"
        except (ValueError, TypeError):
            return str(val)
    if col == "impliedVolatility":
        try:
            return f"{float(val) * 100:.1f}%"
        except (ValueError, TypeError):
            return str(val)
    if isinstance(val, float):
        return f"{val:.4f}".rstrip("0").rstrip(".")
    return str(val)


def _itm_style(row: pd.Series) -> str:
    return "bold green" if row.get("inTheMoney") else ""


def _build_chain_table(df: pd.DataFrame, title: str, current_price: float | None) -> Table:
    table = Table(title=title, show_header=True, header_style="bold cyan")
    for _, label, justify in _CHAIN_COLS:
        table.add_column(label, justify=justify)

    for _, row in df.iterrows():
        itm = bool(row.get("inTheMoney", False))
        style = "bold green" if itm else ""
        cells = [_fmt_chain_val(col, row.get(col)) for col, _, _ in _CHAIN_COLS]
        table.add_row(*cells, style=style)

    return table


@click.command()
@click.argument("ticker")
@click.option("--expiry", "-e", default=None, metavar="YYYY-MM-DD",
              help="Expiration date. If omitted, lists available dates.")
@click.option(
    "--type", "option_type",
    type=click.Choice(["both", "calls", "puts"], case_sensitive=False),
    default="both",
    show_default=True,
    help="Show calls, puts, or both.",
)
@click.option(
    "--output", "-o",
    type=click.Choice(["table", "json", "csv"], case_sensitive=False),
    default="table",
    show_default=True,
    help="Output format.",
)
def options(ticker: str, expiry: str | None, option_type: str, output: str) -> None:
    """Show options chain for TICKER.

    \b
    Omit --expiry to list available expiration dates.

    \b
    Examples:
      yf options AAPL
      yf options AAPL --expiry 2025-06-20
      yf options AAPL --expiry 2025-06-20 --type calls
      yf options AAPL --expiry 2025-06-20 --output csv
    """
    sym = normalize_ticker(ticker)
    try:
        t = yf.Ticker(sym)
        expiry_dates = t.options
    except Exception as e:
        print_error(f"{sym}: {e}")
        return

    if not expiry_dates:
        console.print(f"[yellow]No options data available for {sym}.[/yellow]")
        return

    # No expiry given — list available dates
    if expiry is None:
        table = Table(title=f"{sym} — Available Expiry Dates", show_header=True,
                      header_style="bold cyan")
        table.add_column("#", style="dim", justify="right")
        table.add_column("Expiry Date")
        for i, d in enumerate(expiry_dates, 1):
            table.add_row(str(i), d)
        console.print(table)
        return

    if expiry not in expiry_dates:
        print_error(
            f"Expiry '{expiry}' not found. Run `yf options {sym}` to see available dates."
        )
        return

    try:
        chain = t.option_chain(expiry)
    except Exception as e:
        print_error(f"{sym} options {expiry}: {e}")
        return

    # Current price for ITM context (best-effort)
    try:
        current_price = t.fast_info.last_price
    except Exception:
        current_price = None

    sections: list[tuple[str, pd.DataFrame]] = []
    if option_type in ("both", "calls"):
        sections.append(("Calls", chain.calls))
    if option_type in ("both", "puts"):
        sections.append(("Puts", chain.puts))

    if output == "json":
        result = {}
        for label, df in sections:
            result[label.lower()] = pd.json_normalize(
                df.to_dict(orient="records")
            ).to_dict(orient="records")
        print_json(result)
        return

    if output == "csv":
        for label, df in sections:
            if len(sections) > 1:
                console.print(f"# {label}")
            print_csv(df)
        return

    for label, df in sections:
        title = f"{sym} — {label}  (expiry: {expiry})"
        if current_price:
            title += f"  |  spot: {current_price:.2f}"
        console.print(_build_chain_table(df, title, current_price))

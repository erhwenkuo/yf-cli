import click
import pandas as pd
import yfinance as yf
from rich.console import Console
from rich.table import Table

from yf_cli.formatters import print_csv, print_error, print_json
from yf_cli.utils import normalize_ticker

console = Console()


def _fetch(ticker_obj: yf.Ticker, stmt_type: str, freq: str) -> pd.DataFrame:
    if stmt_type == "income":
        if freq == "quarterly":
            return ticker_obj.get_income_stmt(freq="quarterly")
        if freq == "ttm":
            return ticker_obj.get_income_stmt(freq="trailing")
        return ticker_obj.get_income_stmt(freq="yearly")
    if stmt_type == "balance":
        if freq == "quarterly":
            return ticker_obj.get_balance_sheet(freq="quarterly")
        return ticker_obj.get_balance_sheet(freq="yearly")
    # cashflow
    if freq == "quarterly":
        return ticker_obj.get_cash_flow(freq="quarterly")
    if freq == "ttm":
        return ticker_obj.get_cash_flow(freq="trailing")
    return ticker_obj.get_cash_flow(freq="yearly")


def _fmt_value(val) -> str:
    if pd.isna(val):
        return "—"
    if isinstance(val, (int, float)):
        if abs(val) >= 1_000_000_000:
            return f"{val / 1_000_000_000:.2f}B"
        if abs(val) >= 1_000_000:
            return f"{val / 1_000_000:.2f}M"
        if abs(val) >= 1_000:
            return f"{val / 1_000:.2f}K"
        return f"{val:.2f}"
    return str(val)


@click.command()
@click.argument("ticker")
@click.option(
    "--type", "stmt_type",
    type=click.Choice(["income", "balance", "cashflow"], case_sensitive=False),
    default="income",
    show_default=True,
    help="Statement type.",
)
@click.option(
    "--freq",
    type=click.Choice(["annual", "quarterly", "ttm"], case_sensitive=False),
    default="annual",
    show_default=True,
    help="Reporting frequency (ttm not available for balance sheet).",
)
@click.option(
    "--output", "-o",
    type=click.Choice(["table", "json", "csv"], case_sensitive=False),
    default="table",
    show_default=True,
    help="Output format.",
)
def financials(ticker: str, stmt_type: str, freq: str, output: str) -> None:
    """Show financial statements for TICKER.

    \b
    Examples:
      yf financials AAPL
      yf financials AAPL --type balance --freq quarterly
      yf financials AAPL --type cashflow --freq ttm --output json
    """
    sym = normalize_ticker(ticker)
    try:
        t = yf.Ticker(sym)
        df = _fetch(t, stmt_type, freq)
    except Exception as e:
        print_error(f"{sym}: {e}")
        return

    if df is None or df.empty:
        console.print(f"[yellow]No {stmt_type} data for {sym}.[/yellow]")
        return

    # Columns are dates; format them
    df.columns = [c.strftime("%Y-%m-%d") if hasattr(c, "strftime") else str(c) for c in df.columns]

    if output == "json":
        print_json(df)
        return

    if output == "csv":
        print_csv(df)
        return

    titles = {"income": "Income Statement", "balance": "Balance Sheet", "cashflow": "Cash Flow"}
    title = f"{sym} — {titles[stmt_type]} ({freq})"

    table = Table(title=title, show_header=True, header_style="bold cyan")
    table.add_column("Item", style="bold", min_width=30)
    for col in df.columns:
        table.add_column(col, justify="right")

    for idx, row in df.iterrows():
        table.add_row(str(idx), *[_fmt_value(v) for v in row])

    console.print(table)

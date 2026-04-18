import click
import yfinance as yf
from rich.console import Console
from rich.table import Table

from yf_cli.formatters import print_csv, print_error, print_json
from yf_cli.utils import normalize_ticker

console = Console()


@click.command()
@click.argument("ticker")
@click.option(
    "--output", "-o",
    type=click.Choice(["table", "json", "csv"], case_sensitive=False),
    default="table",
    show_default=True,
    help="Output format.",
)
def actions(ticker: str, output: str) -> None:
    """Show combined dividends and stock splits for TICKER.

    \b
    Examples:
      yf actions AAPL
      yf actions MSFT --output csv
    """
    sym = normalize_ticker(ticker)
    try:
        df = yf.Ticker(sym).get_actions()
    except Exception as e:
        print_error(f"{sym}: {e}")
        return

    if df is None or df.empty:
        console.print(f"[yellow]No actions data for {sym}.[/yellow]")
        return

    df.index = df.index.strftime("%Y-%m-%d")
    df.index.name = "Date"

    if output == "json":
        print_json(df)
        return
    if output == "csv":
        print_csv(df)
        return

    table = Table(title=f"{sym} — Actions", show_header=True, header_style="bold cyan")
    table.add_column("Date", style="dim")
    for col in df.columns:
        table.add_column(col, justify="right")

    for date, row in df.iterrows():
        vals = []
        for col, val in row.items():
            if col == "Stock Splits":
                vals.append(f"{val:.2f}:1" if val else "—")
            else:
                vals.append(f"{val:.4f}" if val else "—")
        table.add_row(str(date), *vals)

    console.print(table)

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
def splits(ticker: str, output: str) -> None:
    """Show stock split history for TICKER.

    \b
    Examples:
      yf splits AAPL
      yf splits TSLA --output json
    """
    sym = normalize_ticker(ticker)
    try:
        series = yf.Ticker(sym).get_splits()
    except Exception as e:
        print_error(f"{sym}: {e}")
        return

    if series is None or series.empty:
        console.print(f"[yellow]No split data for {sym}.[/yellow]")
        return

    import pandas as pd
    df = pd.DataFrame({"Ratio": series})
    df.index = df.index.strftime("%Y-%m-%d")
    df.index.name = "Date"

    if output == "json":
        print_json(df)
        return
    if output == "csv":
        print_csv(df)
        return

    table = Table(title=f"{sym} — Stock Splits", show_header=True, header_style="bold cyan")
    table.add_column("Date", style="dim")
    table.add_column("Ratio", justify="right")
    for date, row in df.iterrows():
        table.add_row(str(date), f"{row['Ratio']:.2f}:1")
    console.print(table)

import click
import yfinance as yf
from rich.console import Console
from rich.table import Table

from yf_cli.formatters import print_error, print_json
from yf_cli.utils import VALID_INTERVALS, VALID_PERIODS, normalize_ticker, parse_date

console = Console()


@click.command()
@click.argument("ticker")
@click.option(
    "--period", "-p",
    type=click.Choice(VALID_PERIODS, case_sensitive=False),
    default="1mo",
    show_default=True,
    help="Time period (ignored if --start/--end given).",
)
@click.option(
    "--interval", "-i",
    type=click.Choice(VALID_INTERVALS, case_sensitive=False),
    default="1d",
    show_default=True,
    help="Data interval.",
)
@click.option("--start", default=None, metavar="YYYY-MM-DD", help="Start date.")
@click.option("--end", default=None, metavar="YYYY-MM-DD", help="End date.")
@click.option(
    "--output", "-o",
    type=click.Choice(["table", "json", "csv"], case_sensitive=False),
    default="table",
    show_default=True,
    help="Output format.",
)
def history(
    ticker: str,
    period: str,
    interval: str,
    start: str | None,
    end: str | None,
    output: str,
) -> None:
    """Show historical OHLCV price data for TICKER.

    \b
    Examples:
      yf history AAPL
      yf history AAPL --period 6mo --interval 1wk
      yf history AAPL --start 2024-01-01 --end 2024-12-31
      yf history AAPL --period 1y --output csv > aapl.csv
    """
    sym = normalize_ticker(ticker)
    start = parse_date(start)
    end = parse_date(end)

    kwargs: dict = {"interval": interval, "auto_adjust": True}
    if start or end:
        kwargs["start"] = start
        kwargs["end"] = end
    else:
        kwargs["period"] = period

    try:
        t = yf.Ticker(sym)
        df = t.history(**kwargs)
    except Exception as e:
        print_error(f"{sym}: {e}")
        return

    if df is None or df.empty:
        console.print(f"[yellow]No data for {sym}.[/yellow]")
        return

    # Keep only relevant columns
    all_cols = ["Open", "High", "Low", "Close", "Volume", "Dividends", "Stock Splits"]
    keep = [c for c in all_cols if c in df.columns]
    df = df[keep]
    df.index = df.index.strftime("%Y-%m-%d")

    if output == "json":
        print_json(df)
        return

    if output == "csv":
        import sys
        sys.stdout.write(df.to_csv())
        return

    table = Table(
        title=f"{sym} — {period if not start else f'{start} → {end or 'today'}'}",
        show_header=True,
        header_style="bold cyan",
    )
    table.add_column("Date", style="dim")
    for col in df.columns:
        table.add_column(col, justify="right")

    for date, row in df.iterrows():
        formatted = []
        for col, val in row.items():
            if col == "Volume":
                formatted.append(f"{int(val):,}" if val and val == val else "—")
            elif col in ("Dividends", "Stock Splits"):
                formatted.append(f"{val:.4f}" if val else "—")
            else:
                formatted.append(f"{val:.4f}" if val == val else "—")
        table.add_row(str(date), *formatted)

    console.print(table)

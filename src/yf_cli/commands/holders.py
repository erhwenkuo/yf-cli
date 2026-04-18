import click
import yfinance as yf
from rich.console import Console
from rich.table import Table

from yf_cli.formatters import print_csv, print_error, print_json
from yf_cli.utils import normalize_ticker

console = Console()


def _fmt_val(val) -> str:
    if val != val or val is None:  # NaN check
        return "—"
    if isinstance(val, float) and abs(val) >= 1_000_000_000:
        return f"{val / 1_000_000_000:.2f}B"
    if isinstance(val, float) and abs(val) >= 1_000_000:
        return f"{val / 1_000_000:.2f}M"
    if isinstance(val, (int, float)) and abs(val) >= 1_000:
        return f"{val:,.0f}"
    return str(val)


def _print_holders_table(df, title: str) -> None:
    if df is None or df.empty:
        console.print("[yellow]No data available.[/yellow]")
        return
    df = df.copy()
    if hasattr(df.index, "strftime"):
        df.index = df.index.strftime("%Y-%m-%d")
    table = Table(title=title, show_header=True, header_style="bold cyan")
    table.add_column("#", style="dim", justify="right")
    for col in df.columns:
        table.add_column(str(col))
    for i, (_, row) in enumerate(df.iterrows(), 1):
        table.add_row(str(i), *[_fmt_val(v) for v in row])
    console.print(table)


@click.command()
@click.argument("ticker")
@click.option(
    "--type", "holder_type",
    type=click.Choice(["major", "institutional", "mutualfund", "insider"], case_sensitive=False),
    default="major",
    show_default=True,
    help="Holder category.",
)
@click.option(
    "--output", "-o",
    type=click.Choice(["table", "json", "csv"], case_sensitive=False),
    default="table",
    show_default=True,
    help="Output format.",
)
def holders(ticker: str, holder_type: str, output: str) -> None:
    """Show ownership data for TICKER.

    \b
    Types:
      major          Major shareholders (default)
      institutional  Institutional investors
      mutualfund     Mutual fund holders
      insider        Insider transactions

    \b
    Examples:
      yf holders AAPL
      yf holders MSFT --type institutional
      yf holders TSLA --type insider --output csv
    """
    sym = normalize_ticker(ticker)
    try:
        t = yf.Ticker(sym)
        if holder_type == "major":
            data = t.get_major_holders()
        elif holder_type == "institutional":
            data = t.get_institutional_holders()
        elif holder_type == "mutualfund":
            data = t.get_mutualfund_holders()
        else:
            data = t.get_insider_transactions()
    except Exception as e:
        print_error(f"{sym}: {e}")
        return

    if data is None or (hasattr(data, "empty") and data.empty):
        console.print(f"[yellow]No {holder_type} holder data for {sym}.[/yellow]")
        return

    if output == "json":
        print_json(data)
        return
    if output == "csv":
        print_csv(data)
        return

    titles = {
        "major": f"{sym} — Major Holders",
        "institutional": f"{sym} — Institutional Holders",
        "mutualfund": f"{sym} — Mutual Fund Holders",
        "insider": f"{sym} — Insider Transactions",
    }
    _print_holders_table(data, titles[holder_type])

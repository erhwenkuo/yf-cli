import click
import yfinance as yf
from rich.console import Console
from rich.table import Table

from yf_cli.formatters import print_csv, print_error, print_json
from yf_cli.utils import normalize_ticker

console = Console()


def _print_df_table(df, title: str, col_styles: dict | None = None) -> None:
    if df is None or df.empty:
        console.print("[yellow]No data available.[/yellow]")
        return
    df = df.copy()
    if hasattr(df.index, "strftime"):
        df.index = df.index.strftime("%Y-%m-%d")
    table = Table(title=title, show_header=True, header_style="bold cyan")
    table.add_column("Date" if df.index.name in (None, "Date") else str(df.index.name), style="dim")
    for col in df.columns:
        style = (col_styles or {}).get(str(col), "")
        table.add_column(str(col), justify="right", style=style)
    for idx, row in df.iterrows():
        table.add_row(str(idx), *[str(v) if v == v else "—" for v in row])
    console.print(table)


@click.command()
@click.argument("ticker")
@click.option(
    "--type", "analyst_type",
    type=click.Choice(
        ["targets", "recommendations", "upgrades", "estimates"], case_sensitive=False
    ),
    default="targets",
    show_default=True,
    help="Data type to display.",
)
@click.option(
    "--output", "-o",
    type=click.Choice(["table", "json", "csv"], case_sensitive=False),
    default="table",
    show_default=True,
    help="Output format.",
)
def analyst(ticker: str, analyst_type: str, output: str) -> None:
    """Show analyst data for TICKER.

    \b
    Types:
      targets          Analyst price targets (default)
      recommendations  Ratings summary (Strong Buy / Buy / Hold …)
      upgrades         Recent upgrades and downgrades
      estimates        Earnings per share estimates

    \b
    Examples:
      yf analyst AAPL
      yf analyst AAPL --type recommendations
      yf analyst AAPL --type upgrades --output json
    """
    sym = normalize_ticker(ticker)
    try:
        t = yf.Ticker(sym)
        if analyst_type == "targets":
            data = t.get_analyst_price_targets()
        elif analyst_type == "recommendations":
            data = t.get_recommendations_summary()
        elif analyst_type == "upgrades":
            data = t.get_upgrades_downgrades()
        else:
            data = t.get_earnings_estimate()
    except Exception as e:
        print_error(f"{sym}: {e}")
        return

    is_empty = (
        data is None
        or (isinstance(data, dict) and not data)
        or (hasattr(data, "empty") and data.empty)
    )
    if is_empty:
        console.print(f"[yellow]No {analyst_type} data for {sym}.[/yellow]")
        return

    titles = {
        "targets": f"{sym} — Analyst Price Targets",
        "recommendations": f"{sym} — Recommendations Summary",
        "upgrades": f"{sym} — Upgrades / Downgrades",
        "estimates": f"{sym} — EPS Estimates",
    }

    if output == "json":
        print_json(data)
        return
    if output == "csv":
        print_csv(data if hasattr(data, "to_csv") else None)
        return

    # targets comes back as a plain dict {current, high, low, mean, median}
    if isinstance(data, dict):
        from rich.panel import Panel
        from rich.table import Table as _Table
        tbl = _Table(show_header=False, box=None, padding=(0, 2))
        tbl.add_column("Field", style="bold", width=12)
        tbl.add_column("Value", justify="right")
        for k, v in data.items():
            tbl.add_row(k.title(), f"{v:,.4f}".rstrip("0").rstrip(".") if v else "—")
        console.print(Panel(tbl, title=f"[bold cyan]{titles[analyst_type]}[/bold cyan]",
                            expand=False))
        return

    _print_df_table(data, titles[analyst_type])

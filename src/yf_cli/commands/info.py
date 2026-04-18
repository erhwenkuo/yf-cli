import click
import yfinance as yf
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from yf_cli.formatters import print_error, print_json
from yf_cli.utils import normalize_ticker

console = Console()

_INFO_SECTIONS = {
    "Profile": [
        ("longName", "Name"),
        ("symbol", "Symbol"),
        ("exchange", "Exchange"),
        ("quoteType", "Type"),
        ("sector", "Sector"),
        ("industry", "Industry"),
        ("country", "Country"),
        ("city", "City"),
        ("website", "Website"),
        ("fullTimeEmployees", "Employees"),
    ],
    "Market Data": [
        ("currentPrice", "Price"),
        ("marketCap", "Market Cap"),
        ("enterpriseValue", "Enterprise Value"),
        ("beta", "Beta"),
        ("52WeekHigh", "52W High"),
        ("52WeekLow", "52W Low"),
        ("averageVolume", "Avg Volume"),
        ("dividendYield", "Div Yield"),
        ("payoutRatio", "Payout Ratio"),
    ],
    "Valuation": [
        ("trailingPE", "P/E (TTM)"),
        ("forwardPE", "P/E (Fwd)"),
        ("priceToBook", "P/B"),
        ("priceToSalesTrailing12Months", "P/S"),
        ("enterpriseToEbitda", "EV/EBITDA"),
        ("enterpriseToRevenue", "EV/Revenue"),
    ],
    "Financials": [
        ("totalRevenue", "Revenue"),
        ("grossProfits", "Gross Profit"),
        ("ebitda", "EBITDA"),
        ("netIncomeToCommon", "Net Income"),
        ("totalCash", "Total Cash"),
        ("totalDebt", "Total Debt"),
        ("freeCashflow", "Free Cash Flow"),
        ("returnOnEquity", "ROE"),
        ("returnOnAssets", "ROA"),
        ("profitMargins", "Profit Margin"),
        ("operatingMargins", "Op Margin"),
    ],
}


def _fmt(key: str, val) -> str:
    if val is None:
        return "—"
    if key in ("dividendYield", "payoutRatio", "returnOnEquity", "returnOnAssets",
               "profitMargins", "operatingMargins"):
        try:
            return f"{float(val) * 100:.2f}%"
        except (TypeError, ValueError):
            return str(val)
    if isinstance(val, (int, float)):
        if abs(val) >= 1_000_000_000:
            return f"{val / 1_000_000_000:.2f}B"
        if abs(val) >= 1_000_000:
            return f"{val / 1_000_000:.2f}M"
        if abs(val) >= 1_000:
            return f"{val:,.0f}"
        return f"{val:,.4f}".rstrip("0").rstrip(".")
    return str(val)


@click.command()
@click.argument("ticker")
@click.option(
    "--output", "-o",
    type=click.Choice(["table", "json"], case_sensitive=False),
    default="table",
    show_default=True,
    help="Output format.",
)
def info(ticker: str, output: str) -> None:
    """Show company overview for TICKER.

    \b
    Examples:
      yf info AAPL
      yf info TSLA --output json
    """
    sym = normalize_ticker(ticker)
    try:
        data = yf.Ticker(sym).get_info()
    except Exception as e:
        print_error(f"{sym}: {e}")
        return

    if not data:
        console.print(f"[yellow]No info available for {sym}.[/yellow]")
        return

    if output == "json":
        print_json(data)
        return

    for section, fields in _INFO_SECTIONS.items():
        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Field", style="bold", width=22)
        table.add_column("Value")
        has_data = False
        for key, label in fields:
            val = data.get(key)
            if val is not None:
                table.add_row(label, _fmt(key, val))
                has_data = True
        if has_data:
            console.print(Panel(table, title=f"[bold cyan]{section}[/bold cyan]", expand=False))

    desc = data.get("longBusinessSummary")
    if desc:
        console.print(Panel(desc, title="[bold cyan]Description[/bold cyan]"))

import click
import yfinance as yf
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from yf_cli.formatters import print_error, print_json

console = Console()

# CLI name → yfinance Sector key (title-case as required by the API)
SECTORS: dict[str, str] = {
    "basic-materials": "Basic Materials",
    "communication-services": "Communication Services",
    "consumer-cyclical": "Consumer Cyclical",
    "consumer-defensive": "Consumer Defensive",
    "energy": "Energy",
    "financial-services": "Financial Services",
    "healthcare": "Healthcare",
    "industrials": "Industrials",
    "real-estate": "Real Estate",
    "technology": "Technology",
    "utilities": "Utilities",
}

TOP_TYPES = ["companies", "etfs", "mutual-funds"]


def _fmt(val) -> str:
    if val is None or val != val:
        return "—"
    if isinstance(val, float) and abs(val) >= 1e9:
        return f"{val / 1e9:.2f}B"
    if isinstance(val, float) and abs(val) >= 1e6:
        return f"{val / 1e6:.2f}M"
    if isinstance(val, (int, float)):
        return f"{val:,.4f}".rstrip("0").rstrip(".")
    return str(val)


def _print_dict_panel(data: dict, title: str) -> None:
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Field", style="bold", width=28)
    table.add_column("Value")
    for k, v in data.items():
        table.add_row(str(k), _fmt(v) if not isinstance(v, str) else v)
    console.print(Panel(table, title=f"[bold cyan]{title}[/bold cyan]", expand=False))


def _print_list_table(items: list[dict], title: str, cols: list[tuple[str, str]]) -> None:
    if not items:
        console.print(f"[yellow]No data for {title}.[/yellow]")
        return
    table = Table(title=title, show_header=True, header_style="bold cyan")
    table.add_column("#", style="dim", justify="right")
    for _, label in cols:
        table.add_column(label)
    for i, item in enumerate(items, 1):
        table.add_row(str(i), *[str(item.get(key, "—")) for key, _ in cols])
    console.print(table)


@click.command()
@click.option(
    "--sector", "-s",
    type=click.Choice(list(SECTORS.keys()), case_sensitive=False),
    default=None,
    help="Show sector details.",
)
@click.option(
    "--top", "-t",
    type=click.Choice(TOP_TYPES, case_sensitive=False),
    default="companies",
    show_default=True,
    help="Top entity type (when --sector is given).",
)
@click.option("--list", "list_sectors", is_flag=True, default=False,
              help="List all available sectors.")
@click.option(
    "--output", "-o",
    type=click.Choice(["table", "json"], case_sensitive=False),
    default="table",
    show_default=True,
    help="Output format.",
)
def market(sector: str | None, top: str, list_sectors: bool, output: str) -> None:
    """Show market status or sector data.

    \b
    With no options, shows overall US market status.
    Use --sector to drill into a specific sector.

    \b
    Examples:
      yf market
      yf market --list
      yf market --sector technology
      yf market --sector energy --top etfs
      yf market --sector healthcare --output json
    """
    if list_sectors:
        table = Table(title="Available Sectors", show_header=True, header_style="bold cyan")
        table.add_column("CLI Name", style="bold")
        table.add_column("Sector")
        for cli_name, yf_name in SECTORS.items():
            table.add_row(cli_name, yf_name)
        console.print(table)
        return

    if sector is None:
        # Show US market status
        try:
            m = yf.Market("us_market")
            status = m.status
            summary = m.summary
        except Exception as e:
            print_error(str(e))
            return

        if output == "json":
            print_json({"status": status, "summary": summary})
            return

        if status:
            _print_dict_panel(status, "US Market Status")
        if summary:
            for mkt_id, data in (summary or {}).items():
                if isinstance(data, dict):
                    _print_dict_panel(data, f"Market Summary — {mkt_id}")
        return

    # Sector drill-down
    yf_sector = SECTORS[sector]
    try:
        s = yf.Sector(yf_sector)
    except Exception as e:
        print_error(str(e))
        return

    if output == "json":
        try:
            data: dict = {}
            if top == "companies":
                tc = s.top_companies
                data["top_companies"] = tc.to_dict(orient="records") if tc is not None else []
            elif top == "etfs":
                data["top_etfs"] = s.top_etfs
            else:
                data["top_mutual_funds"] = s.top_mutual_funds
            print_json(data)
        except Exception as e:
            print_error(str(e))
        return

    if top == "companies":
        try:
            df = s.top_companies
            if df is None or df.empty:
                console.print(f"[yellow]No top companies for {yf_sector}.[/yellow]")
                return
            table = Table(
                title=f"{yf_sector} — Top Companies",
                show_header=True, header_style="bold cyan",
            )
            table.add_column("#", style="dim", justify="right")
            for col in df.columns:
                table.add_column(str(col))
            for i, (_, row) in enumerate(df.iterrows(), 1):
                table.add_row(str(i), *[_fmt(v) for v in row])
            console.print(table)
        except Exception as e:
            print_error(str(e))

    elif top == "etfs":
        try:
            etfs = s.top_etfs or {}
            if not etfs:
                console.print(f"[yellow]No top ETFs for {yf_sector}.[/yellow]")
                return
            table = Table(
                title=f"{yf_sector} — Top ETFs",
                show_header=True, header_style="bold cyan",
            )
            table.add_column("Symbol", style="bold white")
            table.add_column("Name")
            for sym, name in etfs.items():
                table.add_row(sym, str(name))
            console.print(table)
        except Exception as e:
            print_error(str(e))

    else:  # mutual-funds
        try:
            funds = s.top_mutual_funds or {}
            if not funds:
                console.print(f"[yellow]No top mutual funds for {yf_sector}.[/yellow]")
                return
            table = Table(
                title=f"{yf_sector} — Top Mutual Funds",
                show_header=True, header_style="bold cyan",
            )
            table.add_column("Symbol", style="bold white")
            table.add_column("Name")
            for sym, name in funds.items():
                table.add_row(sym, str(name))
            console.print(table)
        except Exception as e:
            print_error(str(e))

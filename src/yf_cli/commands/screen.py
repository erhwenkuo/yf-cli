import click
import yfinance as yf
from rich.console import Console
from rich.table import Table

from yf_cli.formatters import print_error, print_json

console = Console()

# Map user-friendly CLI names → yfinance preset keys
PRESETS: dict[str, str] = {
    "day-gainers": "day_gainers",
    "day-losers": "day_losers",
    "most-active": "most_actives",
    "most-shorted": "most_shorted_stocks",
    "aggressive-small-caps": "aggressive_small_caps",
    "small-cap-gainers": "small_cap_gainers",
    "growth-tech": "growth_technology_stocks",
    "undervalued-growth": "undervalued_growth_stocks",
    "undervalued-large-caps": "undervalued_large_caps",
    "conservative-foreign-funds": "conservative_foreign_funds",
    "high-yield-bond": "high_yield_bond",
    "portfolio-anchors": "portfolio_anchors",
    "solid-large-growth-funds": "solid_large_growth_funds",
    "solid-midcap-growth-funds": "solid_midcap_growth_funds",
    "top-mutual-funds": "top_mutual_funds",
    "top-etfs-us": "top_etfs_us",
    "top-performing-etfs": "top_performing_etfs",
    "technology-etfs": "technology_etfs",
    "bond-etfs": "bond_etfs",
}

_DISPLAY_COLS = [
    ("symbol", "Symbol"),
    ("shortName", "Name"),
    ("regularMarketPrice", "Price"),
    ("regularMarketChange", "Change"),
    ("regularMarketChangePercent", "Chg %"),
    ("regularMarketVolume", "Volume"),
    ("marketCap", "Mkt Cap"),
]


def _fmt_screen_val(col: str, val) -> str:
    if val is None or val != val:
        return "—"
    if col == "regularMarketChangePercent":
        pct = float(val)
        sign = "+" if pct >= 0 else ""
        color = "green" if pct >= 0 else "red"
        return f"[{color}]{sign}{pct:.2f}%[/{color}]"
    if col == "regularMarketChange":
        change = float(val)
        sign = "+" if change >= 0 else ""
        color = "green" if change >= 0 else "red"
        return f"[{color}]{sign}{change:.4f}[/{color}]"
    if col == "regularMarketVolume":
        return f"{int(val):,}"
    if col == "marketCap":
        v = float(val)
        if v >= 1e12:
            return f"{v / 1e12:.2f}T"
        if v >= 1e9:
            return f"{v / 1e9:.2f}B"
        if v >= 1e6:
            return f"{v / 1e6:.2f}M"
        return str(val)
    if isinstance(val, float):
        return f"{val:.4f}".rstrip("0").rstrip(".")
    return str(val)


@click.command()
@click.option(
    "--preset", "-p",
    type=click.Choice(list(PRESETS.keys()), case_sensitive=False),
    default=None,
    help="Predefined screener preset.",
)
@click.option("--list", "list_presets", is_flag=True, default=False,
              help="List all available presets.")
@click.option("--limit", "-n", default=25, show_default=True, help="Max results.")
@click.option(
    "--output", "-o",
    type=click.Choice(["table", "json"], case_sensitive=False),
    default="table",
    show_default=True,
    help="Output format.",
)
def screen(preset: str | None, list_presets: bool, limit: int, output: str) -> None:
    """Run a predefined market screener.

    \b
    Examples:
      yf screen --list
      yf screen --preset day-gainers
      yf screen --preset most-active --limit 10 --output json
    """
    if list_presets:
        table = Table(title="Available Screener Presets", show_header=True,
                      header_style="bold cyan")
        table.add_column("Preset", style="bold")
        table.add_column("yfinance key", style="dim")
        for cli_name, yf_key in PRESETS.items():
            table.add_row(cli_name, yf_key)
        console.print(table)
        return

    if preset is None:
        console.print("[yellow]Specify a --preset or use --list to see options.[/yellow]")
        return

    yf_key = PRESETS[preset]
    preset_cfg = yf.PREDEFINED_SCREENER_QUERIES[yf_key]
    # Each preset is a dict with a 'query' key holding the actual EquityQuery object
    query = preset_cfg["query"] if isinstance(preset_cfg, dict) else preset_cfg

    try:
        results = yf.screen(query, size=limit)
    except Exception as e:
        print_error(str(e))
        return

    quotes = (results or {}).get("quotes", [])
    if not quotes:
        console.print(f"[yellow]No results for preset '{preset}'.[/yellow]")
        return

    if output == "json":
        print_json(quotes)
        return

    table = Table(title=f"Screener — {preset}  ({len(quotes)} results)",
                  show_header=True, header_style="bold cyan")
    table.add_column("#", style="dim", justify="right")
    for _, label in _DISPLAY_COLS:
        table.add_column(label, justify="right" if label not in ("Symbol", "Name") else "left")

    for i, q in enumerate(quotes, 1):
        table.add_row(
            str(i),
            *[_fmt_screen_val(col, q.get(col)) for col, _ in _DISPLAY_COLS],
        )
    console.print(table)

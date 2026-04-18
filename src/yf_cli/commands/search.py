import click
import yfinance as yf
from rich.console import Console
from rich.table import Table

from yf_cli.formatters import print_error, print_json

console = Console()


@click.command()
@click.argument("query")
@click.option(
    "--type", "search_type",
    type=click.Choice(["both", "quotes", "news"], case_sensitive=False),
    default="both",
    show_default=True,
    help="Result category.",
)
@click.option("--limit", "-n", default=10, show_default=True, help="Max results per category.")
@click.option(
    "--output", "-o",
    type=click.Choice(["table", "json"], case_sensitive=False),
    default="table",
    show_default=True,
    help="Output format.",
)
def search(query: str, search_type: str, limit: int, output: str) -> None:
    """Search Yahoo Finance for tickers and news.

    \b
    Examples:
      yf search "electric vehicles"
      yf search AAPL --type news --limit 5
      yf search "semiconductor" --type quotes --output json
    """
    try:
        result = yf.Search(
            query,
            max_results=limit,
            news_count=limit if search_type in ("both", "news") else 0,
            enable_fuzzy_query=True,
        )
    except Exception as e:
        print_error(str(e))
        return

    if output == "json":
        data = {}
        if search_type in ("both", "quotes"):
            data["quotes"] = result.quotes
        if search_type in ("both", "news"):
            data["news"] = result.news
        print_json(data)
        return

    if search_type in ("both", "quotes"):
        quotes = result.quotes or []
        if quotes:
            table = Table(
                title=f'Quotes — "{query}"', show_header=True, header_style="bold cyan"
            )
            table.add_column("Symbol", style="bold white")
            table.add_column("Name")
            table.add_column("Type")
            table.add_column("Exchange")
            table.add_column("Score", justify="right")
            for q in quotes[:limit]:
                table.add_row(
                    q.get("symbol", "—"),
                    q.get("longname") or q.get("shortname") or "—",
                    q.get("quoteType", "—"),
                    q.get("exchDisp") or q.get("exchange", "—"),
                    f"{q.get('score', 0):.0f}" if q.get("score") else "—",
                )
            console.print(table)
        else:
            console.print(f'[yellow]No quotes found for "{query}".[/yellow]')

    if search_type in ("both", "news"):
        news = result.news or []
        if news:
            table = Table(
                title=f'News — "{query}"', show_header=True, header_style="bold cyan"
            )
            table.add_column("#", style="dim", justify="right")
            table.add_column("Title")
            table.add_column("Source")
            table.add_column("Published")
            for i, item in enumerate(news[:limit], 1):
                pub = item.get("providerPublishTime", "")
                if pub:
                    from datetime import datetime, timezone
                    try:
                        pub = datetime.fromtimestamp(
                            pub, tz=timezone.utc
                        ).strftime("%Y-%m-%d %H:%M")
                    except Exception:
                        pub = str(pub)
                table.add_row(
                    str(i),
                    item.get("title", "—"),
                    item.get("publisher", "—"),
                    str(pub),
                )
            console.print(table)
        else:
            console.print(f'[yellow]No news found for "{query}".[/yellow]')

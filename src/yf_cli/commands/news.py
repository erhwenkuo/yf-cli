import click
import yfinance as yf
from rich.console import Console
from rich.rule import Rule
from rich.table import Table
from rich.text import Text

from yf_cli.formatters import print_error, print_json
from yf_cli.utils import normalize_ticker

console = Console()

_SUMMARY_WIDTH = 80


def _parse_article(item: dict) -> dict:
    """Normalise a raw news item into a flat dict."""
    content = item.get("content", item)  # handle both nested and flat formats
    provider = content.get("provider", {})
    canonical = content.get("canonicalUrl", content.get("clickThroughUrl", {}))
    pub = content.get("pubDate") or content.get("displayTime", "")
    if pub:
        # Truncate to date + time, drop sub-seconds and timezone suffix for display
        pub = pub[:16].replace("T", " ")
    return {
        "title": content.get("title", "—"),
        "summary": content.get("summary") or content.get("description") or "",
        "publisher": provider.get("displayName") if isinstance(provider, dict) else str(provider),
        "published": pub,
        "url": canonical.get("url", "") if isinstance(canonical, dict) else "",
    }


@click.command()
@click.argument("ticker")
@click.option("--limit", "-n", default=10, show_default=True, help="Number of articles.")
@click.option("--verbose", "-v", is_flag=True, default=False,
              help="Show full article summaries.")
@click.option(
    "--output", "-o",
    type=click.Choice(["table", "json"], case_sensitive=False),
    default="table",
    show_default=True,
    help="Output format.",
)
def news(ticker: str, limit: int, verbose: bool, output: str) -> None:
    """Show recent news articles for TICKER.

    \b
    Examples:
      yf news AAPL
      yf news NVDA --limit 5
      yf news TSLA --verbose
      yf news MSFT --output json
    """
    sym = normalize_ticker(ticker)
    try:
        raw = yf.Ticker(sym).get_news(count=limit)
    except Exception as e:
        print_error(f"{sym}: {e}")
        return

    if not raw:
        console.print(f"[yellow]No news found for {sym}.[/yellow]")
        return

    articles = [_parse_article(item) for item in raw[:limit]]

    if output == "json":
        print_json(articles)
        return

    if verbose:
        # Detailed view: one panel per article
        console.print(Rule(f"[bold cyan]{sym} — News ({len(articles)} articles)[/bold cyan]"))
        for i, a in enumerate(articles, 1):
            console.print(f"\n[bold]{i}. {a['title']}[/bold]")
            console.print(f"   [dim]{a['publisher']}  ·  {a['published']}[/dim]")
            if a["summary"]:
                console.print(f"   {a['summary']}")
            if a["url"]:
                console.print(f"   [blue]{a['url']}[/blue]")
        return

    # Compact table view
    table = Table(
        title=f"{sym} — News",
        show_header=True,
        header_style="bold cyan",
        show_lines=True,
    )
    table.add_column("#", style="dim", justify="right", width=3)
    table.add_column("Title", min_width=40, max_width=60)
    table.add_column("Summary", min_width=30, max_width=_SUMMARY_WIDTH)
    table.add_column("Source", width=18)
    table.add_column("Published", width=16)

    for i, a in enumerate(articles, 1):
        summary = a["summary"]
        if summary and len(summary) > _SUMMARY_WIDTH:
            summary = summary[:_SUMMARY_WIDTH - 1] + "…"
        title_text = Text(a["title"])
        if a["url"]:
            title_text.stylize(f"link {a['url']}")
        table.add_row(
            str(i),
            title_text,
            summary or "—",
            a["publisher"] or "—",
            a["published"] or "—",
        )

    console.print(table)

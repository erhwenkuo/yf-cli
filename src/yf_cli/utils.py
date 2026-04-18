import sys
from datetime import datetime

import click


def normalize_ticker(ticker: str) -> str:
    return ticker.upper().strip()


def normalize_tickers(tickers: tuple[str, ...]) -> list[str]:
    return [normalize_ticker(t) for t in tickers]


def parse_date(value: str | None) -> str | None:
    if value is None:
        return None
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return value
    except ValueError:
        click.echo(f"Error: invalid date '{value}', expected YYYY-MM-DD", err=True)
        sys.exit(1)


VALID_PERIODS = ("1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max")
VALID_INTERVALS = (
    "1m", "2m", "5m", "15m", "30m", "60m", "90m",
    "1h", "1d", "5d", "1wk", "1mo", "3mo",
)

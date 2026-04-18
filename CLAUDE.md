# yf CLI — Project Context for Claude

## Project Description

`yf` is a Python CLI tool that wraps [yfinance](https://github.com/ranaroussi/yfinance) to provide terminal access to Yahoo! Finance data. It is built with [Click](https://click.palletsprojects.com/) for the CLI layer and [Rich](https://github.com/Textualize/rich) for formatted output.

## Development Environment

- **Package manager**: `uv`
- **Python version**: 3.13+ (see `.python-version`)
- **Virtual environment**: `.venv/` (created by `uv venv`)

Always activate the virtual environment before running Python:

```bash
source .venv/bin/activate
```

Install the project in editable mode:

```bash
uv pip install -e .
```

Install with dev dependencies:

```bash
uv pip install -e ".[dev]"
```

## Package Structure

```
yf_cli/
├── pyproject.toml          # Project metadata, dependencies, scripts
├── README.md               # End-user documentation
├── PLAN.md                 # Implementation milestones
├── CLAUDE.md               # This file
├── main.py                 # Legacy entry (replaced by src layout)
└── src/
    └── yf_cli/
        ├── __init__.py
        ├── cli.py              # Main Click group, global options
        ├── commands/
        │   ├── __init__.py
        │   ├── quote.py        # yf quote
        │   ├── history.py      # yf history
        │   ├── info.py         # yf info
        │   ├── financials.py   # yf financials
        │   ├── analyst.py      # yf analyst
        │   ├── holders.py      # yf holders
        │   ├── options.py      # yf options
        │   ├── search.py       # yf search
        │   ├── screen.py       # yf screen
        │   ├── market.py       # yf market
        │   └── news.py         # yf news
        ├── formatters.py       # Rich tables, JSON/CSV serialization
        └── utils.py            # Date helpers, ticker validation
```

## Architecture Decisions

### CLI Entry Point

The `yf` command is registered in `pyproject.toml`:

```toml
[project.scripts]
yf = "yf_cli.cli:cli"
```

### Click Command Structure

All commands are Click commands attached to a top-level `cli` group in `cli.py`. Each command module exposes a single Click command object that is registered in `cli.py`:

```python
from yf_cli.commands.quote import quote
cli.add_command(quote)
```

### Output Formatting

All commands accept `--output [table|json|csv]`. The `formatters.py` module provides:

- `print_table(df, title)` — Rich table from a pandas DataFrame
- `print_json(data)` — Pretty-printed JSON
- `print_csv(df)` — CSV via pandas `.to_csv()`

### yfinance Usage Patterns

| Data Type | yfinance API |
|-----------|-------------|
| Live quote | `Ticker.get_fast_info()` |
| OHLCV history | `Ticker.history(period, interval, start, end)` |
| Company info | `Ticker.get_info()` |
| Income statement | `Ticker.get_income_stmt(freq)` |
| Balance sheet | `Ticker.get_balance_sheet(freq)` |
| Cash flow | `Ticker.get_cash_flow(freq)` |
| Dividends | `Ticker.get_dividends()` |
| Splits | `Ticker.get_splits()` |
| Options | `Ticker.options`, `Ticker.option_chain(date)` |
| Analyst targets | `Ticker.get_analyst_price_targets()` |
| Recommendations | `Ticker.get_recommendations_summary()` |
| Upgrades/downgrades | `Ticker.get_upgrades_downgrades()` |
| Earnings estimates | `Ticker.get_earnings_estimate()` |
| Major holders | `Ticker.get_major_holders()` |
| Institutional | `Ticker.get_institutional_holders()` |
| Insider tx | `Ticker.get_insider_transactions()` |
| Calendar | `Ticker.get_calendar()` |
| News | `Ticker.get_news()` |
| Search | `yf.Search(query, ...)` |
| Screener | `yf.screen(query)` |
| Market status | `yf.Market(market_id)` |
| Sector data | `yf.Sector(sector_key)` |

### Error Handling

- Wrap all `yfinance` calls in try/except and display user-friendly errors via `rich.console.Console().print("[red]Error: ...[/red]")`
- Missing data (None, empty DataFrame) should print a clear "No data available" message, not a stack trace

### Testing

- Mock `yfinance.Ticker` and related classes using `unittest.mock.patch`
- Test formatters independently with fixture DataFrames
- Use `pytest` with `click.testing.CliRunner` for command integration tests

## Key Dependencies

```toml
[project.dependencies]
yfinance = ">=0.2.50"
click = ">=8.1"
rich = ">=13.0"
pandas = ">=2.0"

[project.optional-dependencies]
dev = ["pytest", "pytest-cov", "ruff"]
```

## Conventions

- All command files in `commands/` follow the same pattern: one `@click.command()` function, exported at module level
- DataFrames returned from yfinance are passed directly to formatters — no intermediate transformation unless display requires it
- Ticker symbols are always uppercased before passing to yfinance
- Date arguments use the format `YYYY-MM-DD` (Click `DateTime` type or manual string)

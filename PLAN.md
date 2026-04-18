# yf CLI — Implementation Plan

## Overview

Build a CLI tool `yf` that wraps the [yfinance](https://github.com/ranaroussi/yfinance) library, providing a clean command-line interface to Yahoo! Finance data.

---

## Milestone 1 — Project Bootstrap & Core Infrastructure ✅

**Goal:** Establish project structure, dependencies, and the CLI entry point.

### Tasks

- [x] Update `pyproject.toml` with dependencies (`yfinance`, `click`, `rich`, `pandas`)
- [x] Set up CLI entry point (`yf`) via `pyproject.toml` `[project.scripts]`
- [x] Create package structure under `src/yf_cli/`
  - `__init__.py`
  - `cli.py` — main Click group
  - `formatters.py` — output formatting helpers (table, JSON, CSV)
  - `utils.py` — shared helpers (date parsing, ticker validation)
- [x] Configure `CLAUDE.md` with project context and development instructions
- [x] Install dev dependencies: `pytest`, `pytest-cov`, `ruff`
- [x] Verify `yf --help` works

### Deliverables

- Installable package with `uv pip install -e .`
- `yf --help` showing top-level command group
- Ruff lint passing

---

## Milestone 2 — Quote & Price History Commands ✅

**Goal:** Core price data commands that cover the most common use cases.

### Commands

```
yf quote TICKER [TICKER...]         # Real-time quote (price, change, volume)
yf history TICKER                   # Historical OHLCV data
  --period  [1d|5d|1mo|3mo|6mo|1y|2y|5y|10y|ytd|max]
  --interval [1m|5m|15m|1h|1d|1wk|1mo]
  --start DATE
  --end DATE
  --output  [table|json|csv]
```

### Tasks

- [x] Implement `quote` command using `yf.Ticker.get_fast_info()`
- [x] Implement `history` command using `yf.Ticker.history()`
- [x] Rich table formatting for tabular output
- [x] `--output json` and `--output csv` output modes
- [x] Support multiple tickers for `quote` (space-separated)
- [x] Unit tests for formatters

### Deliverables

- `yf quote AAPL MSFT GOOGL` shows live prices in a table
- `yf history AAPL --period 1mo --output csv` streams CSV

---

## Milestone 3 — Company Info & Financials Commands ✅

**Goal:** Expose fundamental data — company profile, financial statements, dividends.

### Commands

```
yf info TICKER                       # Company overview (sector, employees, description)
yf financials TICKER                 # Income statement / balance sheet / cash flow
  --type [income|balance|cashflow]
  --freq  [annual|quarterly|ttm]
  --output [table|json|csv]
yf dividends TICKER                  # Dividend history
yf splits TICKER                     # Stock split history
yf actions TICKER                    # Combined dividends + splits
```

### Tasks

- [x] Implement `info` command using `Ticker.get_info()`
- [x] Implement `financials` command with type/freq switching
- [x] Implement `dividends`, `splits`, `actions` commands
- [x] Pretty-print large numeric values (millions/billions suffix)
- [x] Tests for each command with mocked yfinance responses

### Deliverables

- `yf info TSLA` shows company profile card
- `yf financials AAPL --type income --freq quarterly --output json`

---

## Milestone 4 — Analyst & Ownership Data Commands ✅

**Goal:** Expose analyst recommendations, price targets, and holder information.

### Commands

```
yf analyst TICKER                    # Analyst price targets & recommendations summary
  --type [targets|recommendations|upgrades|estimates]
yf holders TICKER                    # Ownership breakdown
  --type [major|institutional|mutualfund|insider]
yf calendar TICKER                   # Earnings & event calendar
```

### Tasks

- [x] Implement `analyst` command with sub-type routing
- [x] Implement `holders` command
- [x] Implement `calendar` command using `Ticker.get_calendar()`
- [x] Handle missing/empty data gracefully with informative messages
- [x] Tests for edge cases (no analyst coverage, missing data)

### Deliverables

- `yf analyst AAPL --type recommendations` shows ratings table
- `yf holders MSFT --type institutional` shows top holders

---

## Milestone 5 — Options Data Commands ✅

**Goal:** Expose options chain data.

### Commands

```
yf options TICKER                    # List available expiration dates
yf options TICKER --expiry DATE      # Show calls & puts for an expiry
  --type [calls|puts|both]
  --output [table|json|csv]
```

### Tasks

- [x] Implement `options` command using `Ticker.options` and `Ticker.option_chain()`
- [x] Format strike/bid/ask/volume/OI in aligned table
- [x] Highlight in-the-money options with Rich styling
- [x] Tests for options formatting

### Deliverables

- `yf options AAPL` lists expiry dates
- `yf options AAPL --expiry 2025-06-20 --type calls`

---

## Milestone 6 — Search, Screener & Market Commands ✅

**Goal:** Discovery and market-wide data commands.

### Commands

```
yf search QUERY                      # Search tickers and news
  --type [quotes|news|both]
  --limit N
yf screen                            # Run a predefined screener
  --preset [day-gainers|day-losers|most-active|growth-stocks|...]
  --output [table|json]
yf market                            # Market status summary
  --sector SECTOR                    # Top ETFs/companies per sector
```

### Tasks

- [x] Implement `search` using `yf.Search`
- [x] Implement `screen` using `yf.screen()` + `PREDEFINED_SCREENER_QUERIES`
- [x] Implement `market` using `yf.Market` and `yf.Sector`
- [x] List available presets with `yf screen --list`
- [x] Tests for search and screener formatting

### Deliverables

- `yf search "electric vehicles" --type quotes`
- `yf screen --preset day-gainers`
- `yf market --sector technology`

---

## Milestone 7 — News Command ✅

**Goal:** Fetch recent news articles for a ticker or topic.

### Commands

```
yf news TICKER                       # Recent news for a ticker
  --limit N                          # Number of articles (default: 10)
  --output [table|json]
```

### Tasks

- [x] Implement `news` command using `Ticker.get_news()`
- [x] Format articles with title, source, date, URL
- [x] Truncate long summaries with `--verbose` flag for full text

### Deliverables

- `yf news NVDA --limit 5` shows recent headlines

---

## Milestone 8 — Polish, Packaging & Documentation ✅

**Goal:** Production-ready release with full documentation.

### Tasks

- [x] Add `--version` flag
- [x] Add global `--no-color` flag via Click context
- [x] Shell completion support (`yf completion [bash|zsh|fish]`)
- [x] Write comprehensive `README.md` usage examples
- [x] Finalize `CLAUDE.md` with architecture and contribution notes
- [x] Publish-ready `pyproject.toml` (classifiers, license, authors, URLs)
- [x] `Makefile` with `install` / `lint` / `test` / `test-cov` targets
- [x] End-to-end smoke test script (`scripts/smoke_test.sh`)

### Deliverables

- `uv pip install -e .` works cleanly
- All commands documented with examples in README
- `ruff check .` passes with zero errors
- `bash scripts/smoke_test.sh` — 36/36 live API checks passing

---

## Technology Decisions

| Concern | Choice | Reason |
|---------|--------|--------|
| CLI framework | `click` | Composable groups, auto-help, decorators |
| Output formatting | `rich` | Beautiful tables, colors, Markdown |
| Data manipulation | `pandas` (via yfinance) | Already a yfinance dependency |
| Package manager | `uv` | Fast, modern Python tooling |
| Linting | `ruff` | Fast, replaces flake8+isort+black |
| Testing | `pytest` | Standard, great ecosystem |

---

## Package Structure

```
yf_cli/
├── pyproject.toml              # Dependencies, classifiers, entry point
├── Makefile                    # install / lint / test / test-cov targets
├── README.md
├── PLAN.md
├── CLAUDE.md
├── scripts/
│   └── smoke_test.sh           # End-to-end live API smoke test (36 checks)
├── tests/
│   ├── test_formatters.py
│   ├── test_quote.py
│   ├── test_history.py
│   ├── test_info.py
│   ├── test_financials.py
│   ├── test_dividends_splits_actions.py
│   ├── test_analyst.py
│   ├── test_holders.py
│   ├── test_calendar.py
│   ├── test_options.py
│   ├── test_search.py
│   ├── test_screen.py
│   ├── test_market.py
│   └── test_news.py
└── src/
    └── yf_cli/
        ├── __init__.py         # __version__
        ├── cli.py              # Main Click group + global options
        ├── formatters.py       # Rich table + JSON/CSV output helpers
        ├── utils.py            # Date parsing, ticker normalisation, constants
        └── commands/
            ├── __init__.py
            ├── actions.py      # yf actions   — dividends + splits combined
            ├── analyst.py      # yf analyst   -- price targets / recommendations / upgrades / estimates
            ├── calendar.py     # yf calendar  — earnings & event calendar
            ├── completion.py   # yf completion — shell completion setup (bash/zsh/fish)
            ├── dividends.py    # yf dividends — dividend history
            ├── financials.py   # yf financials — income / balance / cashflow
            ├── history.py      # yf history   — historical OHLCV prices
            ├── holders.py      # yf holders   — major / institutional / mutualfund / insider
            ├── info.py         # yf info      — company overview
            ├── market.py       # yf market    — market status & sector data
            ├── news.py         # yf news      — recent news articles
            ├── options.py      # yf options   — options chain (ITM highlighted)
            ├── quote.py        # yf quote     — real-time quotes
            ├── screen.py       # yf screen    — predefined market screeners
            ├── search.py       # yf search    — ticker & news search
            └── splits.py       # yf splits    — stock split history
```

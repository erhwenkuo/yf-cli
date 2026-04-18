from unittest.mock import MagicMock, patch

import pandas as pd
from click.testing import CliRunner

from yf_cli.cli import cli

_STATUS = {"marketState": "REGULAR", "tradingSession": "REGULAR"}
_SUMMARY = {
    "^GSPC": {"shortName": "S&P 500", "regularMarketPrice": 4800.0,
               "regularMarketChange": 20.0, "regularMarketChangePercent": 0.42}
}
_TOP_COMPANIES_DF = pd.DataFrame({
    "name": ["Apple Inc.", "Microsoft"],
    "symbol": ["AAPL", "MSFT"],
    "marketCap": [2_700_000_000_000, 3_100_000_000_000],
}, index=["AAPL", "MSFT"])


def _mock_market():
    m = MagicMock()
    m.status = _STATUS
    m.summary = _SUMMARY
    return m


def _mock_sector(top_companies=_TOP_COMPANIES_DF, top_etfs=None, top_mutual_funds=None):
    s = MagicMock()
    s.top_companies = top_companies
    s.top_etfs = top_etfs or {"QQQ": "Invesco QQQ", "XLK": "Tech Select SPDR"}
    s.top_mutual_funds = top_mutual_funds or {"VGTSX": "Vanguard Total Intl"}
    return s


@patch("yf_cli.commands.market.yf.Market")
def test_market_status(mock_market_cls):
    mock_market_cls.return_value = _mock_market()
    result = CliRunner().invoke(cli, ["market"])
    assert result.exit_code == 0
    assert "REGULAR" in result.output


@patch("yf_cli.commands.market.yf.Market")
def test_market_status_json(mock_market_cls):
    mock_market_cls.return_value = _mock_market()
    result = CliRunner().invoke(cli, ["market", "--output", "json"])
    assert result.exit_code == 0
    assert '"status"' in result.output


@patch("yf_cli.commands.market.yf.Sector")
def test_market_sector_companies(mock_sector_cls):
    mock_sector_cls.return_value = _mock_sector()
    result = CliRunner().invoke(cli, ["market", "--sector", "technology"])
    assert result.exit_code == 0
    assert "Apple" in result.output or "AAPL" in result.output


@patch("yf_cli.commands.market.yf.Sector")
def test_market_sector_etfs(mock_sector_cls):
    mock_sector_cls.return_value = _mock_sector()
    result = CliRunner().invoke(cli, ["market", "--sector", "technology", "--top", "etfs"])
    assert result.exit_code == 0
    assert "QQQ" in result.output


@patch("yf_cli.commands.market.yf.Sector")
def test_market_sector_mutual_funds(mock_sector_cls):
    mock_sector_cls.return_value = _mock_sector()
    result = CliRunner().invoke(cli, ["market", "--sector", "technology", "--top", "mutual-funds"])
    assert result.exit_code == 0
    assert "VGTSX" in result.output


def test_market_list_sectors():
    result = CliRunner().invoke(cli, ["market", "--list"])
    assert result.exit_code == 0
    assert "technology" in result.output
    assert "healthcare" in result.output

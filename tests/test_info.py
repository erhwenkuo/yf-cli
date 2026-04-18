from unittest.mock import patch

from click.testing import CliRunner

from yf_cli.cli import cli

_SAMPLE_INFO = {
    "symbol": "AAPL",
    "longName": "Apple Inc.",
    "sector": "Technology",
    "industry": "Consumer Electronics",
    "country": "United States",
    "fullTimeEmployees": 150000,
    "currentPrice": 175.0,
    "marketCap": 2_800_000_000_000,
    "trailingPE": 28.5,
    "totalRevenue": 394_000_000_000,
    "profitMargins": 0.253,
    "longBusinessSummary": "Apple Inc. designs and sells consumer electronics.",
}


@patch("yf_cli.commands.info.yf.Ticker")
def test_info_table(mock_ticker):
    mock_ticker.return_value.get_info.return_value = _SAMPLE_INFO
    result = CliRunner().invoke(cli, ["info", "AAPL"])
    assert result.exit_code == 0
    assert "Apple Inc." in result.output
    assert "Technology" in result.output


@patch("yf_cli.commands.info.yf.Ticker")
def test_info_json(mock_ticker):
    mock_ticker.return_value.get_info.return_value = _SAMPLE_INFO
    result = CliRunner().invoke(cli, ["info", "AAPL", "--output", "json"])
    assert result.exit_code == 0
    assert '"symbol"' in result.output


@patch("yf_cli.commands.info.yf.Ticker")
def test_info_empty(mock_ticker):
    mock_ticker.return_value.get_info.return_value = {}
    result = CliRunner().invoke(cli, ["info", "AAPL"])
    assert result.exit_code == 0
    assert "No info" in result.output


@patch("yf_cli.commands.info.yf.Ticker")
def test_info_formats_billions(mock_ticker):
    mock_ticker.return_value.get_info.return_value = _SAMPLE_INFO
    result = CliRunner().invoke(cli, ["info", "AAPL"])
    assert result.exit_code == 0
    assert "2800.00B" in result.output or "2.80" in result.output

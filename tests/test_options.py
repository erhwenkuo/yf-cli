from unittest.mock import MagicMock, patch

import pandas as pd
from click.testing import CliRunner

from yf_cli.cli import cli


def _calls_df():
    return pd.DataFrame({
        "strike": [170.0, 175.0, 180.0, 185.0, 190.0],
        "lastPrice": [12.5, 8.3, 4.9, 2.1, 0.85],
        "bid": [12.4, 8.2, 4.8, 2.0, 0.80],
        "ask": [12.6, 8.4, 5.0, 2.2, 0.90],
        "change": [0.5, -0.1, 0.2, -0.3, 0.05],
        "percentChange": [4.2, -1.2, 4.3, -12.5, 6.25],
        "volume": [1200, 850, 3400, 900, 200],
        "openInterest": [5000, 4200, 8100, 3300, 1100],
        "impliedVolatility": [0.28, 0.27, 0.26, 0.29, 0.32],
        "inTheMoney": [True, True, False, False, False],
    })


def _puts_df():
    return pd.DataFrame({
        "strike": [170.0, 175.0, 180.0, 185.0, 190.0],
        "lastPrice": [0.9, 1.5, 3.2, 6.8, 11.4],
        "bid": [0.85, 1.4, 3.1, 6.7, 11.3],
        "ask": [0.95, 1.6, 3.3, 6.9, 11.5],
        "change": [0.05, 0.1, -0.2, 0.4, -0.6],
        "percentChange": [5.88, 7.14, -5.88, 6.25, -5.0],
        "volume": [300, 700, 2100, 1500, 600],
        "openInterest": [1200, 3400, 6700, 4500, 2100],
        "impliedVolatility": [0.27, 0.26, 0.27, 0.28, 0.30],
        "inTheMoney": [False, False, True, True, True],
    })


def _mock_ticker(expiry_dates=("2025-06-20", "2025-09-19"), calls=None, puts=None):
    t = MagicMock()
    t.options = expiry_dates
    chain = MagicMock()
    chain.calls = calls if calls is not None else _calls_df()
    chain.puts = puts if puts is not None else _puts_df()
    t.option_chain.return_value = chain
    t.fast_info.last_price = 177.5
    return t


@patch("yf_cli.commands.options.yf.Ticker")
def test_options_list_expiries(mock_ticker):
    mock_ticker.return_value = _mock_ticker()
    result = CliRunner().invoke(cli, ["options", "AAPL"])
    assert result.exit_code == 0
    assert "2025-06-20" in result.output
    assert "2025-09-19" in result.output


@patch("yf_cli.commands.options.yf.Ticker")
def test_options_no_expiry_data(mock_ticker):
    mock_ticker.return_value = _mock_ticker(expiry_dates=())
    result = CliRunner().invoke(cli, ["options", "AAPL"])
    assert result.exit_code == 0
    assert "No options data" in result.output


@patch("yf_cli.commands.options.yf.Ticker")
def test_options_chain_both(mock_ticker):
    mock_ticker.return_value = _mock_ticker()
    result = CliRunner().invoke(cli, ["options", "AAPL", "--expiry", "2025-06-20"])
    assert result.exit_code == 0
    assert "Calls" in result.output
    assert "Puts" in result.output
    assert "170" in result.output


@patch("yf_cli.commands.options.yf.Ticker")
def test_options_chain_calls_only(mock_ticker):
    mock_ticker.return_value = _mock_ticker()
    args = ["options", "AAPL", "--expiry", "2025-06-20", "--type", "calls"]
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0
    assert "Calls" in result.output
    assert "Puts" not in result.output


@patch("yf_cli.commands.options.yf.Ticker")
def test_options_chain_puts_only(mock_ticker):
    mock_ticker.return_value = _mock_ticker()
    args = ["options", "AAPL", "--expiry", "2025-06-20", "--type", "puts"]
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0
    assert "Puts" in result.output
    assert "Calls" not in result.output


@patch("yf_cli.commands.options.yf.Ticker")
def test_options_chain_csv(mock_ticker):
    mock_ticker.return_value = _mock_ticker()
    result = CliRunner().invoke(
        cli, ["options", "AAPL", "--expiry", "2025-06-20", "--output", "csv"]
    )
    assert result.exit_code == 0
    assert "strike" in result.output


@patch("yf_cli.commands.options.yf.Ticker")
def test_options_chain_json(mock_ticker):
    mock_ticker.return_value = _mock_ticker()
    result = CliRunner().invoke(
        cli, ["options", "AAPL", "--expiry", "2025-06-20", "--output", "json"]
    )
    assert result.exit_code == 0
    assert '"calls"' in result.output
    assert '"puts"' in result.output


@patch("yf_cli.commands.options.yf.Ticker")
def test_options_invalid_expiry(mock_ticker):
    mock_ticker.return_value = _mock_ticker()
    result = CliRunner().invoke(cli, ["options", "AAPL", "--expiry", "2099-01-01"])
    assert result.exit_code == 0
    assert "not found" in result.output


@patch("yf_cli.commands.options.yf.Ticker")
def test_options_itm_shown(mock_ticker):
    mock_ticker.return_value = _mock_ticker()
    args = ["options", "AAPL", "--expiry", "2025-06-20", "--type", "calls"]
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0
    # ITM rows are green-styled; just verify the table rendered without error
    assert "Strike" in result.output

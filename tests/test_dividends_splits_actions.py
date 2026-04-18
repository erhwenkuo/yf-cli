from unittest.mock import patch

import pandas as pd
from click.testing import CliRunner

from yf_cli.cli import cli


def _div_series():
    idx = pd.to_datetime(["2023-02-10", "2023-05-12", "2023-08-11"])
    s = pd.Series([0.23, 0.24, 0.24], index=idx, name="Dividends")
    s.index.name = "Date"
    return s


def _split_series():
    idx = pd.to_datetime(["2020-08-31", "2014-06-09"])
    s = pd.Series([4.0, 7.0], index=idx, name="Stock Splits")
    s.index.name = "Date"
    return s


def _actions_df():
    idx = pd.to_datetime(["2023-02-10", "2020-08-31"])
    return pd.DataFrame(
        {"Dividends": [0.23, 0.0], "Stock Splits": [0.0, 4.0]},
        index=idx,
    )


# --- dividends ---

@patch("yf_cli.commands.dividends.yf.Ticker")
def test_dividends_table(mock_ticker):
    mock_ticker.return_value.get_dividends.return_value = _div_series()
    result = CliRunner().invoke(cli, ["dividends", "AAPL"])
    assert result.exit_code == 0
    assert "0.2300" in result.output


@patch("yf_cli.commands.dividends.yf.Ticker")
def test_dividends_csv(mock_ticker):
    mock_ticker.return_value.get_dividends.return_value = _div_series()
    result = CliRunner().invoke(cli, ["dividends", "AAPL", "--output", "csv"])
    assert result.exit_code == 0
    assert "Dividend" in result.output


@patch("yf_cli.commands.dividends.yf.Ticker")
def test_dividends_empty(mock_ticker):
    mock_ticker.return_value.get_dividends.return_value = pd.Series([], dtype=float)
    result = CliRunner().invoke(cli, ["dividends", "AAPL"])
    assert result.exit_code == 0
    assert "No dividend" in result.output


# --- splits ---

@patch("yf_cli.commands.splits.yf.Ticker")
def test_splits_table(mock_ticker):
    mock_ticker.return_value.get_splits.return_value = _split_series()
    result = CliRunner().invoke(cli, ["splits", "AAPL"])
    assert result.exit_code == 0
    assert "4.00:1" in result.output


@patch("yf_cli.commands.splits.yf.Ticker")
def test_splits_empty(mock_ticker):
    mock_ticker.return_value.get_splits.return_value = pd.Series([], dtype=float)
    result = CliRunner().invoke(cli, ["splits", "AAPL"])
    assert result.exit_code == 0
    assert "No split" in result.output


# --- actions ---

@patch("yf_cli.commands.actions.yf.Ticker")
def test_actions_table(mock_ticker):
    mock_ticker.return_value.get_actions.return_value = _actions_df()
    result = CliRunner().invoke(cli, ["actions", "AAPL"])
    assert result.exit_code == 0
    assert "Dividends" in result.output


@patch("yf_cli.commands.actions.yf.Ticker")
def test_actions_csv(mock_ticker):
    mock_ticker.return_value.get_actions.return_value = _actions_df()
    result = CliRunner().invoke(cli, ["actions", "AAPL", "--output", "csv"])
    assert result.exit_code == 0
    assert "Dividends" in result.output


@patch("yf_cli.commands.actions.yf.Ticker")
def test_actions_empty(mock_ticker):
    mock_ticker.return_value.get_actions.return_value = pd.DataFrame()
    result = CliRunner().invoke(cli, ["actions", "AAPL"])
    assert result.exit_code == 0
    assert "No actions" in result.output

from unittest.mock import patch

import pandas as pd
from click.testing import CliRunner

from yf_cli.cli import cli


def _targets_dict():
    # Real API returns a plain dict, not a DataFrame
    return {"current": 175.0, "high": 250.0, "low": 140.0, "mean": 210.5, "median": 215.0}


def _reco_df():
    return pd.DataFrame(
        {"period": ["0m", "-1m", "-2m"], "strongBuy": [15, 14, 13],
         "buy": [10, 11, 12], "hold": [8, 7, 9], "sell": [2, 2, 1], "strongSell": [0, 0, 0]},
    )


def _upgrades_df():
    idx = pd.to_datetime(["2024-01-12", "2024-01-09"])
    return pd.DataFrame(
        {"Firm": ["Citi", "UBS"], "To Grade": ["Buy", "Sell"], "From Grade": ["Hold", "Buy"],
         "Action": ["up", "down"]},
        index=idx,
    )


def _estimates_df():
    return pd.DataFrame(
        {"avg": [6.5, 7.2], "low": [6.0, 6.8], "high": [7.0, 7.6]},
        index=["0q", "+1q"],
    )


@patch("yf_cli.commands.analyst.yf.Ticker")
def test_analyst_targets_table(mock_ticker):
    mock_ticker.return_value.get_analyst_price_targets.return_value = _targets_dict()
    result = CliRunner().invoke(cli, ["analyst", "AAPL"])
    assert result.exit_code == 0
    assert "210" in result.output or "High" in result.output


@patch("yf_cli.commands.analyst.yf.Ticker")
def test_analyst_recommendations(mock_ticker):
    mock_ticker.return_value.get_recommendations_summary.return_value = _reco_df()
    result = CliRunner().invoke(cli, ["analyst", "AAPL", "--type", "recommendations"])
    assert result.exit_code == 0
    assert "strongBuy" in result.output


@patch("yf_cli.commands.analyst.yf.Ticker")
def test_analyst_upgrades(mock_ticker):
    mock_ticker.return_value.get_upgrades_downgrades.return_value = _upgrades_df()
    result = CliRunner().invoke(cli, ["analyst", "AAPL", "--type", "upgrades"])
    assert result.exit_code == 0
    assert "Citi" in result.output


@patch("yf_cli.commands.analyst.yf.Ticker")
def test_analyst_estimates(mock_ticker):
    mock_ticker.return_value.get_earnings_estimate.return_value = _estimates_df()
    result = CliRunner().invoke(cli, ["analyst", "AAPL", "--type", "estimates"])
    assert result.exit_code == 0
    assert "avg" in result.output


@patch("yf_cli.commands.analyst.yf.Ticker")
def test_analyst_json(mock_ticker):
    mock_ticker.return_value.get_analyst_price_targets.return_value = _targets_dict()
    result = CliRunner().invoke(cli, ["analyst", "AAPL", "--output", "json"])
    assert result.exit_code == 0
    assert '"current"' in result.output or "current" in result.output


@patch("yf_cli.commands.analyst.yf.Ticker")
def test_analyst_empty(mock_ticker):
    mock_ticker.return_value.get_analyst_price_targets.return_value = {}
    result = CliRunner().invoke(cli, ["analyst", "AAPL"])
    assert result.exit_code == 0
    assert "No targets data" in result.output

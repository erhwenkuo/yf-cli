from unittest.mock import patch

import pandas as pd
from click.testing import CliRunner

from yf_cli.cli import cli


def _sample_stmt():
    cols = pd.to_datetime(["2023-09-30", "2022-09-30", "2021-09-30"])
    return pd.DataFrame(
        {
            cols[0]: [394_000_000_000, 170_000_000_000, 100_000_000_000],
            cols[1]: [365_000_000_000, 152_000_000_000, 93_000_000_000],
            cols[2]: [274_000_000_000, 105_000_000_000, 63_000_000_000],
        },
        index=["TotalRevenue", "GrossProfit", "NetIncome"],
    )


@patch("yf_cli.commands.financials.yf.Ticker")
def test_financials_income_table(mock_ticker):
    mock_ticker.return_value.get_income_stmt.return_value = _sample_stmt()
    result = CliRunner().invoke(cli, ["financials", "AAPL"])
    assert result.exit_code == 0
    assert "TotalRevenue" in result.output


@patch("yf_cli.commands.financials.yf.Ticker")
def test_financials_csv(mock_ticker):
    mock_ticker.return_value.get_income_stmt.return_value = _sample_stmt()
    result = CliRunner().invoke(cli, ["financials", "AAPL", "--output", "csv"])
    assert result.exit_code == 0
    assert "TotalRevenue" in result.output


@patch("yf_cli.commands.financials.yf.Ticker")
def test_financials_json(mock_ticker):
    mock_ticker.return_value.get_income_stmt.return_value = _sample_stmt()
    result = CliRunner().invoke(cli, ["financials", "AAPL", "--output", "json"])
    assert result.exit_code == 0
    assert "TotalRevenue" in result.output


@patch("yf_cli.commands.financials.yf.Ticker")
def test_financials_balance_quarterly(mock_ticker):
    mock_ticker.return_value.get_balance_sheet.return_value = _sample_stmt()
    result = CliRunner().invoke(cli, ["financials", "AAPL", "--type", "balance", "--freq", "quarterly"])  # noqa: E501
    assert result.exit_code == 0
    mock_ticker.return_value.get_balance_sheet.assert_called_once_with(freq="quarterly")


@patch("yf_cli.commands.financials.yf.Ticker")
def test_financials_empty(mock_ticker):
    mock_ticker.return_value.get_income_stmt.return_value = pd.DataFrame()
    result = CliRunner().invoke(cli, ["financials", "AAPL"])
    assert result.exit_code == 0
    assert "No income data" in result.output

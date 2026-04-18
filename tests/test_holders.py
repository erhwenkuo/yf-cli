from unittest.mock import patch

import pandas as pd
from click.testing import CliRunner

from yf_cli.cli import cli


def _major_df():
    return pd.DataFrame(
        {"Value": ["61.24%", "0.07%", "35.69%", "3.00%"]},
        index=["% of Shares Held by All Insider",
               "% of Shares Held by Institutions",
               "% of Float Held by Institutions",
               "Number of Institutions Holding Shares"],
    )


def _institutional_df():
    return pd.DataFrame({
        "Holder": ["Vanguard Group", "BlackRock", "Fidelity"],
        "Shares": [1_300_000_000, 1_000_000_000, 500_000_000],
        "Value": [220_000_000_000, 170_000_000_000, 85_000_000_000],
        "pctHeld": [0.083, 0.064, 0.032],
    })


def _insider_df():
    idx = pd.to_datetime(["2024-01-15", "2024-01-10"])
    return pd.DataFrame({
        "Insider": ["Tim Cook", "Luca Maestri"],
        "Transaction": ["Sale", "Sale"],
        "Shares": [511_000, 200_000],
        "Value": [87_000_000, 34_000_000],
    }, index=idx)


@patch("yf_cli.commands.holders.yf.Ticker")
def test_holders_major_table(mock_ticker):
    mock_ticker.return_value.get_major_holders.return_value = _major_df()
    result = CliRunner().invoke(cli, ["holders", "AAPL"])
    assert result.exit_code == 0
    assert "61.24%" in result.output


@patch("yf_cli.commands.holders.yf.Ticker")
def test_holders_institutional(mock_ticker):
    mock_ticker.return_value.get_institutional_holders.return_value = _institutional_df()
    result = CliRunner().invoke(cli, ["holders", "AAPL", "--type", "institutional"])
    assert result.exit_code == 0
    assert "Vanguard" in result.output


@patch("yf_cli.commands.holders.yf.Ticker")
def test_holders_insider(mock_ticker):
    mock_ticker.return_value.get_insider_transactions.return_value = _insider_df()
    result = CliRunner().invoke(cli, ["holders", "AAPL", "--type", "insider"])
    assert result.exit_code == 0
    assert "Tim Cook" in result.output


@patch("yf_cli.commands.holders.yf.Ticker")
def test_holders_csv(mock_ticker):
    mock_ticker.return_value.get_institutional_holders.return_value = _institutional_df()
    args = ["holders", "AAPL", "--type", "institutional", "--output", "csv"]
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0
    assert "Vanguard" in result.output


@patch("yf_cli.commands.holders.yf.Ticker")
def test_holders_empty(mock_ticker):
    mock_ticker.return_value.get_major_holders.return_value = pd.DataFrame()
    result = CliRunner().invoke(cli, ["holders", "AAPL"])
    assert result.exit_code == 0
    assert "No major holder" in result.output

from unittest.mock import patch

import pandas as pd
from click.testing import CliRunner

from yf_cli.cli import cli


def _sample_history():
    idx = pd.to_datetime(["2024-01-02", "2024-01-03", "2024-01-04"])
    df = pd.DataFrame(
        {
            "Open": [185.0, 184.0, 186.0],
            "High": [187.0, 185.5, 188.0],
            "Low": [183.0, 182.0, 185.0],
            "Close": [186.0, 184.5, 187.0],
            "Volume": [40_000_000, 38_000_000, 42_000_000],
            "Dividends": [0.0, 0.0, 0.0],
            "Stock Splits": [0.0, 0.0, 0.0],
        },
        index=idx,
    )
    df.index.name = "Date"
    return df


@patch("yf_cli.commands.history.yf.Ticker")
def test_history_table(mock_ticker):
    mock_ticker.return_value.history.return_value = _sample_history()
    runner = CliRunner()
    result = runner.invoke(cli, ["history", "AAPL"])
    assert result.exit_code == 0
    assert "2024-0" in result.output  # Rich may truncate in narrow test terminal


@patch("yf_cli.commands.history.yf.Ticker")
def test_history_csv(mock_ticker):
    mock_ticker.return_value.history.return_value = _sample_history()
    runner = CliRunner()
    result = runner.invoke(cli, ["history", "AAPL", "--output", "csv"])
    assert result.exit_code == 0
    assert "Open" in result.output
    assert "2024-01-02" in result.output


@patch("yf_cli.commands.history.yf.Ticker")
def test_history_json(mock_ticker):
    mock_ticker.return_value.history.return_value = _sample_history()
    runner = CliRunner()
    result = runner.invoke(cli, ["history", "AAPL", "--output", "json"])
    assert result.exit_code == 0
    assert "Open" in result.output


@patch("yf_cli.commands.history.yf.Ticker")
def test_history_period_flag(mock_ticker):
    mock_ticker.return_value.history.return_value = _sample_history()
    runner = CliRunner()
    result = runner.invoke(cli, ["history", "AAPL", "--period", "6mo", "--interval", "1wk"])
    assert result.exit_code == 0
    _, call_kwargs = mock_ticker.return_value.history.call_args
    assert call_kwargs["period"] == "6mo"
    assert call_kwargs["interval"] == "1wk"


@patch("yf_cli.commands.history.yf.Ticker")
def test_history_date_range(mock_ticker):
    mock_ticker.return_value.history.return_value = _sample_history()
    runner = CliRunner()
    result = runner.invoke(cli, ["history", "AAPL", "--start", "2024-01-01", "--end", "2024-03-31"])
    assert result.exit_code == 0
    _, call_kwargs = mock_ticker.return_value.history.call_args
    assert call_kwargs["start"] == "2024-01-01"
    assert call_kwargs["end"] == "2024-03-31"


@patch("yf_cli.commands.history.yf.Ticker")
def test_history_empty(mock_ticker):
    mock_ticker.return_value.history.return_value = pd.DataFrame()
    runner = CliRunner()
    result = runner.invoke(cli, ["history", "AAPL"])
    assert result.exit_code == 0

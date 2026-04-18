from datetime import datetime
from unittest.mock import patch

from click.testing import CliRunner

from yf_cli.cli import cli

_SAMPLE_CALENDAR = {
    "Earnings Date": [datetime(2024, 1, 25), datetime(2024, 1, 31)],
    "Earnings Average": 2.1,
    "Earnings Low": 1.98,
    "Earnings High": 2.32,
    "Revenue Average": 117_900_000_000,
    "Revenue Low": 115_000_000_000,
    "Revenue High": 121_000_000_000,
    "Ex-Dividend Date": datetime(2024, 2, 9),
    "Dividend Date": datetime(2024, 2, 15),
}


@patch("yf_cli.commands.calendar.yf.Ticker")
def test_calendar_table(mock_ticker):
    mock_ticker.return_value.get_calendar.return_value = _SAMPLE_CALENDAR
    result = CliRunner().invoke(cli, ["calendar", "AAPL"])
    assert result.exit_code == 0
    assert "Earnings" in result.output
    assert "2024-01-25" in result.output


@patch("yf_cli.commands.calendar.yf.Ticker")
def test_calendar_json(mock_ticker):
    mock_ticker.return_value.get_calendar.return_value = _SAMPLE_CALENDAR
    result = CliRunner().invoke(cli, ["calendar", "AAPL", "--output", "json"])
    assert result.exit_code == 0
    assert "Earnings" in result.output


@patch("yf_cli.commands.calendar.yf.Ticker")
def test_calendar_empty(mock_ticker):
    mock_ticker.return_value.get_calendar.return_value = {}
    result = CliRunner().invoke(cli, ["calendar", "AAPL"])
    assert result.exit_code == 0
    assert "No calendar" in result.output


@patch("yf_cli.commands.calendar.yf.Ticker")
def test_calendar_none(mock_ticker):
    mock_ticker.return_value.get_calendar.return_value = None
    result = CliRunner().invoke(cli, ["calendar", "AAPL"])
    assert result.exit_code == 0
    assert "No calendar" in result.output

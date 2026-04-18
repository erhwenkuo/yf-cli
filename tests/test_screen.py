from unittest.mock import patch

from click.testing import CliRunner

from yf_cli.cli import cli

_SAMPLE_QUOTES = [
    {"symbol": "AAPL", "shortName": "Apple Inc.", "regularMarketPrice": 175.0,
     "regularMarketChange": 3.5, "regularMarketChangePercent": 2.04,
     "regularMarketVolume": 52_000_000, "marketCap": 2_700_000_000_000},
    {"symbol": "MSFT", "shortName": "Microsoft", "regularMarketPrice": 420.0,
     "regularMarketChange": 5.0, "regularMarketChangePercent": 1.20,
     "regularMarketVolume": 20_000_000, "marketCap": 3_100_000_000_000},
]


@patch("yf_cli.commands.screen.yf.screen")
def test_screen_table(mock_screen):
    mock_screen.return_value = {"quotes": _SAMPLE_QUOTES}
    result = CliRunner().invoke(cli, ["screen", "--preset", "day-gainers"])
    assert result.exit_code == 0
    assert "AAPL" in result.output
    assert "MSFT" in result.output


@patch("yf_cli.commands.screen.yf.screen")
def test_screen_json(mock_screen):
    mock_screen.return_value = {"quotes": _SAMPLE_QUOTES}
    result = CliRunner().invoke(cli, ["screen", "--preset", "most-active", "--output", "json"])
    assert result.exit_code == 0
    assert "AAPL" in result.output


@patch("yf_cli.commands.screen.yf.screen")
def test_screen_empty(mock_screen):
    mock_screen.return_value = {"quotes": []}
    result = CliRunner().invoke(cli, ["screen", "--preset", "day-losers"])
    assert result.exit_code == 0
    assert "No results" in result.output


def test_screen_list_presets():
    result = CliRunner().invoke(cli, ["screen", "--list"])
    assert result.exit_code == 0
    assert "day-gainers" in result.output
    assert "most-active" in result.output


def test_screen_no_preset():
    result = CliRunner().invoke(cli, ["screen"])
    assert result.exit_code == 0
    assert "--list" in result.output or "Specify" in result.output

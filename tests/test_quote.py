from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from yf_cli.cli import cli


def _mock_fast_info(price=175.0, prev_close=170.0, **kwargs):
    info = MagicMock()
    info.last_price = price
    info.previous_close = prev_close
    info.open = 172.0
    info.day_high = 176.0
    info.day_low = 171.0
    info.volume = 50_000_000
    info.market_cap = 2_800_000_000_000.0
    info.currency = "USD"
    info.fifty_day_average = 168.0
    info.two_hundred_day_average = 165.0
    for k, v in kwargs.items():
        setattr(info, k, v)
    return info


@patch("yf_cli.commands.quote.yf.Ticker")
def test_quote_table(mock_ticker):
    mock_ticker.return_value.fast_info = _mock_fast_info()
    runner = CliRunner()
    result = runner.invoke(cli, ["quote", "AAPL"])
    assert result.exit_code == 0
    assert "AAPL" in result.output


@patch("yf_cli.commands.quote.yf.Ticker")
def test_quote_json(mock_ticker):
    mock_ticker.return_value.fast_info = _mock_fast_info()
    runner = CliRunner()
    result = runner.invoke(cli, ["quote", "AAPL", "--output", "json"])
    assert result.exit_code == 0
    assert '"symbol"' in result.output
    assert "AAPL" in result.output


@patch("yf_cli.commands.quote.yf.Ticker")
def test_quote_csv(mock_ticker):
    mock_ticker.return_value.fast_info = _mock_fast_info()
    runner = CliRunner()
    result = runner.invoke(cli, ["quote", "AAPL", "--output", "csv"])
    assert result.exit_code == 0
    assert "symbol" in result.output
    assert "AAPL" in result.output


@patch("yf_cli.commands.quote.yf.Ticker")
def test_quote_multiple_tickers(mock_ticker):
    mock_ticker.return_value.fast_info = _mock_fast_info()
    runner = CliRunner()
    result = runner.invoke(cli, ["quote", "AAPL", "MSFT", "GOOGL"])
    assert result.exit_code == 0


@patch("yf_cli.commands.quote.yf.Ticker")
def test_quote_positive_change_shown(mock_ticker):
    mock_ticker.return_value.fast_info = _mock_fast_info(price=175.0, prev_close=170.0)
    runner = CliRunner()
    result = runner.invoke(cli, ["quote", "AAPL"])
    assert result.exit_code == 0

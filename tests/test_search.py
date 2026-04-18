from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from yf_cli.cli import cli

_SAMPLE_QUOTES = [
    {"symbol": "NVDA", "longname": "NVIDIA Corporation", "quoteType": "EQUITY",
     "exchDisp": "NASDAQ", "score": 1722050},
    {"symbol": "NVDS", "shortname": "NVDS ETF", "quoteType": "ETF",
     "exchDisp": "NYSE", "score": 20000},
]

_SAMPLE_NEWS = [
    {"title": "NVIDIA Hits Record High", "publisher": "Reuters",
     "providerPublishTime": 1704067200},
    {"title": "GPU Demand Surges", "publisher": "Bloomberg",
     "providerPublishTime": 1704153600},
]


def _mock_search(quotes=_SAMPLE_QUOTES, news=_SAMPLE_NEWS):
    m = MagicMock()
    m.quotes = quotes
    m.news = news
    return m


@patch("yf_cli.commands.search.yf.Search")
def test_search_both(mock_search_cls):
    mock_search_cls.return_value = _mock_search()
    result = CliRunner().invoke(cli, ["search", "nvidia"])
    assert result.exit_code == 0
    assert "NVDA" in result.output
    assert "NVIDIA Hits Record High" in result.output


@patch("yf_cli.commands.search.yf.Search")
def test_search_quotes_only(mock_search_cls):
    mock_search_cls.return_value = _mock_search()
    result = CliRunner().invoke(cli, ["search", "nvidia", "--type", "quotes"])
    assert result.exit_code == 0
    assert "NVDA" in result.output
    assert "NVIDIA Hits Record High" not in result.output


@patch("yf_cli.commands.search.yf.Search")
def test_search_news_only(mock_search_cls):
    mock_search_cls.return_value = _mock_search()
    result = CliRunner().invoke(cli, ["search", "nvidia", "--type", "news"])
    assert result.exit_code == 0
    assert "NVIDIA Hits Record High" in result.output
    assert "NVDA" not in result.output


@patch("yf_cli.commands.search.yf.Search")
def test_search_json(mock_search_cls):
    mock_search_cls.return_value = _mock_search()
    result = CliRunner().invoke(cli, ["search", "nvidia", "--output", "json"])
    assert result.exit_code == 0
    assert '"quotes"' in result.output
    assert '"news"' in result.output


@patch("yf_cli.commands.search.yf.Search")
def test_search_empty_quotes(mock_search_cls):
    mock_search_cls.return_value = _mock_search(quotes=[], news=[])
    result = CliRunner().invoke(cli, ["search", "xyzxyz"])
    assert result.exit_code == 0
    assert "No quotes found" in result.output


@patch("yf_cli.commands.search.yf.Search")
def test_search_limit(mock_search_cls):
    mock_search_cls.return_value = _mock_search()
    result = CliRunner().invoke(cli, ["search", "nvidia", "--limit", "1"])
    assert result.exit_code == 0
    _, call_kwargs = mock_search_cls.call_args
    assert call_kwargs["max_results"] == 1

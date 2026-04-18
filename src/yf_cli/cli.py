import click

from yf_cli import __version__
from yf_cli.commands.actions import actions
from yf_cli.commands.analyst import analyst
from yf_cli.commands.calendar import calendar
from yf_cli.commands.completion import completion
from yf_cli.commands.dividends import dividends
from yf_cli.commands.financials import financials
from yf_cli.commands.history import history
from yf_cli.commands.holders import holders
from yf_cli.commands.info import info
from yf_cli.commands.market import market
from yf_cli.commands.news import news
from yf_cli.commands.options import options
from yf_cli.commands.quote import quote
from yf_cli.commands.screen import screen
from yf_cli.commands.search import search
from yf_cli.commands.splits import splits


@click.group()
@click.version_option(__version__, prog_name="yf")
@click.option("--no-color", is_flag=True, default=False, help="Disable colored output.")
@click.pass_context
def cli(ctx: click.Context, no_color: bool) -> None:
    """yf — Yahoo! Finance data from your terminal.

    Powered by yfinance. Use --help on any command for details.
    """
    ctx.ensure_object(dict)
    ctx.obj["no_color"] = no_color

    if no_color:
        import os
        os.environ["NO_COLOR"] = "1"


cli.add_command(quote)
cli.add_command(history)
cli.add_command(info)
cli.add_command(financials)
cli.add_command(dividends)
cli.add_command(splits)
cli.add_command(actions)
cli.add_command(analyst)
cli.add_command(holders)
cli.add_command(calendar)
cli.add_command(options)
cli.add_command(search)
cli.add_command(screen)
cli.add_command(market)
cli.add_command(news)
cli.add_command(completion)

import json
import sys

import pandas as pd
from rich.console import Console
from rich.table import Table

console = Console()
err_console = Console(stderr=True)


def print_table(df: pd.DataFrame, title: str = "") -> None:
    if df is None or df.empty:
        err_console.print("[yellow]No data available.[/yellow]")
        return

    table = Table(title=title, show_header=True, header_style="bold cyan")
    table.add_column("", style="dim")
    for col in df.columns:
        table.add_column(str(col))

    for idx, row in df.iterrows():
        table.add_row(str(idx), *[str(v) for v in row])

    console.print(table)


def print_dict_table(data: dict, title: str = "") -> None:
    if not data:
        err_console.print("[yellow]No data available.[/yellow]")
        return

    table = Table(title=title, show_header=True, header_style="bold cyan")
    table.add_column("Field", style="bold")
    table.add_column("Value")

    for key, value in data.items():
        table.add_row(str(key), str(value))

    console.print(table)


def print_json(data) -> None:
    if isinstance(data, pd.DataFrame):
        data = json.loads(data.to_json())
    console.print_json(json.dumps(data, default=str))


def print_csv(df: pd.DataFrame) -> None:
    if df is None or df.empty:
        err_console.print("[yellow]No data available.[/yellow]")
        return
    sys.stdout.write(df.to_csv())


def print_error(message: str) -> None:
    err_console.print(f"[red]Error:[/red] {message}")


def print_warning(message: str) -> None:
    err_console.print(f"[yellow]Warning:[/yellow] {message}")

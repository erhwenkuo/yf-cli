import click
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

console = Console()

_SHELLS = {
    "bash": (
        "Add to ~/.bashrc:",
        'eval "$(_YF_COMPLETE=bash_source yf)"',
    ),
    "zsh": (
        "Add to ~/.zshrc:",
        'eval "$(_YF_COMPLETE=zsh_source yf)"',
    ),
    "fish": (
        "Add to ~/.config/fish/completions/yf.fish:",
        "_YF_COMPLETE=fish_source yf | source",
    ),
}


@click.command()
@click.argument("shell", type=click.Choice(list(_SHELLS.keys())), required=False)
def completion(shell: str | None) -> None:
    """Print shell completion setup instructions.

    \b
    Examples:
      yf completion
      yf completion bash
      yf completion zsh
    """
    if shell:
        label, snippet = _SHELLS[shell]
        console.print(f"\n[bold]{label}[/bold]\n")
        console.print(Syntax(snippet, "bash", theme="monokai"))
        console.print()
    else:
        for sh, (label, snippet) in _SHELLS.items():
            console.print(Panel(
                Syntax(snippet, "bash", theme="monokai"),
                title=f"[bold cyan]{sh}[/bold cyan]  —  {label}",
                expand=False,
            ))

from rich.console import Console
from rich.table import Table
from rich.markdown import Markdown
from rich import box

console = Console()

def display_notes_table(notes):
    if not notes:
        console.print("[yellow]No notes found.[/yellow]")
        return

    table = Table(title="Pynotes", box=box.SIMPLE)
    table.add_column("ID", justify="right", style="cyan", no_wrap=True)
    table.add_column("Title", style="magenta")
    table.add_column("Tags", style="green")
    table.add_column("Date", style="dim")

    for note in notes:
        table.add_row(str(note[0]), note[1], note[2], note[3])

    console.print(table)

def display_note(title: str, content: str):
    console.print(f"\n[magenta]# {title}[/magenta]")
    console.print("-" * 50)
    # Renders the text as actual markdown (bolding, code blocks, etc.)
    console.print(Markdown(content))
    console.print("\n")
    
def display_success(message: str):
    console.print(f"[green]✔ {message}[/green]")
    
def display_error(message: str):
    console.print(f"[red]✖ {message}[/red]")

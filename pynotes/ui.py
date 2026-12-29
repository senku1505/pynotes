from rich import box
from rich.console import Console
from rich.markdown import Markdown
from rich.table import Table
from rich.text import Text

console = Console()

# User text is always wrapped in Text: plain strings are parsed as Rich markup,
# which drops or crashes on titles containing [square brackets].


def display_notes_table(notes):
    if not notes:
        console.print("[yellow]No notes found.[/yellow]")
        return

    table = Table(title="Pynotes", box=box.SIMPLE)
    table.add_column("ID", justify="right", style="cyan", no_wrap=True)
    table.add_column("Title", style="magenta")
    table.add_column("Tags", style="green")
    table.add_column("Date", style="dim", no_wrap=True)

    for note in notes:
        table.add_row(
            str(note["id"]),
            Text(note["title"]),
            Text(note["tags"]),
            (note["created_at"] or "")[:10],
        )

    console.print(table)


def display_note(note):
    console.print()
    console.print(Text(f"# {note['title']}", style="magenta"))
    if note["tags"]:
        console.print(Text(f"Tags: {note['tags']}", style="green"))
    # Seconds are stored but not worth showing.
    dates = f"Created: {(note['created_at'] or 'unknown')[:16]}"
    if note["updated_at"] and note["updated_at"] != note["created_at"]:
        dates += f"  Updated: {note['updated_at'][:16]}"
    console.print(Text(dates, style="dim"))
    console.print("-" * 50)
    # Renders the text as actual markdown (bolding, code blocks, etc.)
    console.print(Markdown(note["content"]))
    console.print("\n")


def display_success(message: str):
    console.print(Text(f"✔ {message}", style="green"), soft_wrap=True)


def display_error(message: str):
    console.print(Text(f"✖ {message}", style="red"), soft_wrap=True)

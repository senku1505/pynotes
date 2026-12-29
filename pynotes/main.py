from pathlib import Path
from typing import Annotated, Optional

import typer

from pynotes import db, export as exporter, prompts, ui
from pynotes.editor import EditorError, get_editor

app = typer.Typer(help="A lightning-fast terminal Markdown journal.")

# The upper bound is the largest integer SQLite can store.
NoteId = Annotated[int, typer.Argument(min=1, max=2**63 - 1, help="ID of the note")]
TagFilter = Annotated[Optional[str], typer.Option(help="Only include notes with this tag")]
UseEditor = Annotated[
    bool,
    typer.Option(
        "--editor/--no-editor",
        help="Write the content in $VISUAL or $EDITOR, if either is set",
    ),
]


def fail(message: str):
    ui.display_error(message)
    raise typer.Exit(code=1)


def get_note_or_fail(note_id: int):
    note = db.get_note(note_id)
    if note is None:
        fail(f"Note with ID {note_id} not found.")
    return note


@app.callback()
def main_callback():
    db.init_db()


@app.command()
def init():
    """Create the notes database."""
    ui.display_success(f"Knowledge base initialized at {db.DB_PATH}")


@app.command()
def new(editor: UseEditor = True):
    """Create a note."""
    try:
        data = prompts.prompt_note(use_editor=get_editor() if editor else None)
    except EditorError as error:
        fail(str(error))
    if data is None:
        fail("Note creation cancelled.")
    note_id = db.add_note(**data)
    ui.display_success(f"Note {note_id} saved successfully!")


@app.command(name="list")
def list_notes(tag: TagFilter = None):
    """List notes, newest first."""
    ui.display_notes_table(db.get_notes(tag))


@app.command()
def search(
    terms: Annotated[list[str], typer.Argument(help="Text to find; quote a phrase")],
):
    """Find notes whose title, tags or content contain every term."""
    terms = [term.strip() for term in terms if term.strip()]
    if not terms:
        fail("Enter some text to search for.")
    ui.display_notes_table(db.search_notes(terms))


@app.command()
def view(note_id: NoteId):
    """Show a note."""
    ui.display_note(get_note_or_fail(note_id))


@app.command()
def edit(note_id: NoteId, editor: UseEditor = True):
    """Edit a note."""
    note = get_note_or_fail(note_id)
    ui.display_success(f"Editing note: {note['title']}")
    current = {key: note[key] for key in ("title", "tags", "content")}
    try:
        data = prompts.prompt_note(**current, use_editor=get_editor() if editor else None)
    except EditorError as error:
        fail(str(error))
    if data is None:
        fail("Note edit cancelled.")
    if data == current:
        ui.display_success("No changes made.")
        return
    db.update_note(note_id, **data)
    ui.display_success("Note updated successfully!")


@app.command()
def delete(
    note_id: NoteId,
    yes: Annotated[bool, typer.Option("--yes", "-y", help="Don't ask for confirmation")] = False,
):
    """Permanently delete a note."""
    note = get_note_or_fail(note_id)
    if not yes and not prompts.confirm_delete(note["title"]):
        fail("Note not deleted.")
    db.delete_note(note_id)
    ui.display_success(f"Deleted note: {note['title']}")


@app.command()
def export(
    directory: Annotated[Path, typer.Argument(help="Folder to write to")] = Path("pynotes-export"),
    tag: TagFilter = None,
    force: Annotated[
        bool, typer.Option("--force", help="Write to a folder that already has files in it")
    ] = False,
):
    """Export notes as Markdown files, one per note."""
    notes = db.get_notes(tag)
    if not notes:
        fail("No notes to export.")
    try:
        if not force and directory.is_dir() and any(directory.iterdir()):
            fail(f"{directory} is not empty. Use --force to overwrite files in it.")
        exporter.export_notes(notes, directory)
    except OSError as error:
        fail(f"Export failed: {error}")
    ui.display_success(f"Exported {len(notes)} note(s) to {directory}")


if __name__ == "__main__":
    app()

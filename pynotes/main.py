import typer
from pynotes import db, ui, prompts

app = typer.Typer(help="A lightning-fast terminal Markdown journal.")

@app.command()
def init():
    """Initialize the pynotes database manually."""
    db.init_db()
    ui.display_success("Knowledge base initialized at ~/.pynotes.db")

@app.command()
def new():
    """Create a new note interactively."""
    db.init_db() # Ensures DB exists before writing
    note_data = prompts.prompt_new_note()
    
    if note_data and note_data["title"]:
        db.add_note(note_data["title"], note_data["tags"], note_data["content"])
        ui.display_success("Note saved successfully!")
    else:
        ui.display_error("Note creation cancelled.")

@app.command(name="list")
def list_notes(tag: str = typer.Option(None, help="Filter notes by tag")):
    """List all notes, optionally filtered by tag."""
    db.init_db()
    notes = db.get_notes(tag)
    ui.display_notes_table(notes)

@app.command()
def view(note_id: int):
    """View a specific note by ID."""
    db.init_db()
    note = db.get_note(note_id)
    if note:
        ui.display_note(title=note[0], content=note[1])
    else:
        ui.display_error(f"Note with ID {note_id} not found.")

if __name__ == "__main__":
    app()
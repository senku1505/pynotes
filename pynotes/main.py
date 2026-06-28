import typer
from pynotes import db, ui, prompts

app = typer.Typer(help="A lightning-fast terminal Markdown journal.")

@app.callback()
def main_callback():
    """A lightning-fast terminal Markdown journal."""
    db.init_db()

@app.command()
def init():
    """Initialize the pynotes database manually."""
    ui.display_success("Knowledge base initialized at ~/.pynotes.db")

@app.command()
def new():
    """Create a new note interactively."""
    note_data = prompts.prompt_new_note()
    
    if note_data and note_data["title"]:
        db.add_note(note_data["title"], note_data["tags"], note_data["content"])
        ui.display_success("Note saved successfully!")
    else:
        ui.display_error("Note creation cancelled.")

@app.command(name="list")
def list_notes(tag: str = typer.Option(None, help="Filter notes by tag")):
    """List all notes, optionally filtered by tag."""
    notes = db.get_notes(tag)
    ui.display_notes_table(notes)

@app.command()
def view(note_id: int):
    """View a specific note by ID."""
    note = db.get_note(note_id)
    if note:
        ui.display_note(title=note[0], content=note[2])
    else:
        ui.display_error(f"Note with ID {note_id} not found.")

@app.command()
def edit(note_id: int):
    """Edit an existing note by ID."""
    note = db.get_note(note_id)
    if not note:
        ui.display_error(f"Note with ID {note_id} not found.")
        return
        
    ui.display_success(f"Editing note: {note[0]}")
    note_data = prompts.prompt_edit_note(existing_title=note[0], existing_tags=note[1], existing_content=note[2])
    
    if note_data and note_data["title"]:
        db.update_note(note_id, note_data["title"], note_data["tags"], note_data["content"])
        ui.display_success("Note updated successfully!")
    else:
        ui.display_error("Note edit cancelled.")

if __name__ == "__main__":
    app()
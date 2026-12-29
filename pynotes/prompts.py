import questionary
import typer

from pynotes import editor


def prompt_note(title: str = "", tags: str = "", content: str = "", use_editor: str | None = None):
    """Ask for a note's fields, starting from the given values.

    use_editor is the editor command to write the content in, or None to write
    it in the terminal. Returns None if the user cancels at any prompt.
    """
    title = questionary.text("Title:", default=title).ask()
    if title is None or not title.strip():
        return None

    tags = questionary.text("Tags (comma separated):", default=tags).ask()
    if tags is None:
        return None

    if use_editor:
        content = editor.edit_text(content, use_editor)
    else:
        # multiline=True allows hitting Enter for new lines.
        # The user presses Alt+Enter (or Esc then Enter on Mac) to submit.
        content = questionary.text(
            "Content (Markdown supported - Press Alt+Enter to save):",
            default=content,
            multiline=True,
        ).ask()
        if content is None:
            return None

    return {"title": title.strip(), "tags": tags.strip(), "content": content}


def confirm_delete(title: str) -> bool:
    return typer.confirm(f"Delete '{title}'? This cannot be undone.")

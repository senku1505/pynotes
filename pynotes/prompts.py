import questionary

def prompt_new_note():
    title = questionary.text("Enter note title:").ask()
    if not title:
        return None
    
    tags = questionary.text("Enter tags (comma separated):").ask()
    
    # multiline=True allows hitting Enter for new lines. 
    # The user presses Alt+Enter (or Esc then Enter on Mac) to submit.
    content = questionary.text(
        "Content (Markdown supported - Press Alt+Enter to save):", 
        multiline=True
    ).ask()
    
    return {
        "title": title,
        "tags": tags,
        "content": content
    }
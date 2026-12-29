# Pynotes

[![PyPI version](https://img.shields.io/pypi/v/pynotes-cli.svg)](https://pypi.org/project/pynotes-cli/)
[![Supported Python versions](https://img.shields.io/pypi/pyversions/pynotes-cli.svg)](https://pypi.org/project/pynotes-cli/)

Pynotes is a lightning-fast terminal-based Markdown personal journal and notes tool. It allows you to seamlessly create, read, list, and filter your notes directly from the command line, while storing everything locally in a lightweight SQLite database.

## What it Does

- **Create & Edit**: Interactively create notes with titles, tags, and Markdown content. Edit existing notes smoothly.
- **List & Filter**: View all your notes, newest first, in a beautifully formatted table or filter them down by a tag.
- **Search**: Find notes by their title, tags, or content.
- **Your Editor**: Write notes in `$VISUAL` or `$EDITOR` if you have one set.
- **Export**: Save your notes as Markdown files.
- **View Notes**: Render your notes with full Markdown syntax highlighting right in your terminal.
- **Local Storage**: Keeps all your data secure and accessible on your local machine (`~/.pynotes.db`).

## Project Structure

```text
pynotes/
├── pyproject.toml      # Project metadata and dependencies configuration
├── README.md           # Project documentation and instructions
├── tests/              # Test suite
├── web/                # Browser demo, which runs the published package with Pyodide
├── vercel.json         # Hosts web/ as a static site
└── pynotes/            # Main application package
    ├── __init__.py     # Marks the directory as a Python package
    ├── main.py         # Entry point defining the CLI commands using Typer
    ├── db.py           # Handles SQLite database connection and queries
    ├── editor.py       # Opens notes in an external editor
    ├── export.py       # Writes notes to Markdown files
    ├── ui.py           # Manages terminal output rendering using Rich
    └── prompts.py      # Handles interactive user inputs using Questionary
```

## Tech Stack

- **[Python 3.10+](https://www.python.org/)**
- **[Typer](https://typer.tiangolo.com/)**: For building the powerful command-line interface.
- **[Rich](https://rich.readthedocs.io/)**: For beautiful terminal formatting, tables, and Markdown rendering.
- **[Questionary](https://questionary.readthedocs.io/)**: For interactive and user-friendly CLI prompts.
- **[SQLite3](https://docs.python.org/3/library/sqlite3.html)**: For local database storage (built-in).

## Instructions to Run

### 1. Installation

**From PyPI (Recommended)**
You can install [`pynotes-cli`](https://pypi.org/project/pynotes-cli/) directly from PyPI:
```bash
pip install pynotes-cli
```

**From Source (For Developers)**
If you want to modify the code, install it in editable mode:
```bash
# Clone the repository and navigate to the directory
git clone https://github.com/senku1505/pynotes.git
cd pynotes

# Install the package and its dependencies
pip install -e ".[dev]"

# Run the tests
pytest
```

### 2. Usage

Once installed, the `pynotes` command will be globally available in your terminal environment.

**Initialize the Database:**
Initialize your local database at `~/.pynotes.db`.
```bash
pynotes init
```

**Create a New Note:**
```bash
pynotes new
```
Follow the interactive prompts to add your title, tags, and Markdown content. Press `Alt+Enter` (or `Esc` then `Enter` on Mac) to save the content.

If `$VISUAL` or `$EDITOR` is set, the content opens in that editor instead; save and close it to save the note. Graphical editors need a flag that makes them wait, such as `EDITOR="code --wait"`. Pass `--no-editor` to write in the terminal.

**List All Notes:**
```bash
pynotes list
```

**Filter Notes by Tag:**
```bash
pynotes list --tag <your-tag>
```
This matches whole tags, ignoring case: `work` does not match `homework`.

**Search Notes:**
Find notes containing every term in their title, tags, or content. Quote a phrase to match it exactly.
```bash
pynotes search milk "shopping list"
```

**View a Specific Note:**
View the full rendered Markdown of a note by providing its ID.
```bash
pynotes view <note_id>
```

**Edit a Note:**
Edit the title, tags, or content of an existing note.
```bash
pynotes edit <note_id>
```

**Delete a Note:**
Permanently delete a note. Add `--yes` to skip the confirmation.
```bash
pynotes delete <note_id>
```

**Export Notes:**
Write each note to its own Markdown file, with its title, tags, and dates at the top. The folder defaults to `pynotes-export`.
```bash
pynotes export <folder>
pynotes export <folder> --tag <your-tag>
```
If the folder already has files in it, add `--force` to overwrite them. Files left over from deleted or renamed notes are not removed.

## Browser Demo

`web/` is a static page that runs pynotes in the browser. Notes stay in the tab and disappear on reload. To try it locally:
```bash
python -m http.server --directory web
```
Then open http://localhost:8000. To host it, import the repository in Vercel; `vercel.json` has the settings. The demo uses the version of pynotes pinned in `web/app.js`, so update that after a release.

## License

[MIT](https://github.com/senku1505/pynotes/blob/main/LICENSE)

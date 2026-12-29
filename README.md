# Pynotes

Pynotes is a terminal tool for keeping Markdown notes in a local SQLite database.

[PyPI](https://pypi.org/project/pynotes-cli/)

![pynotes listing notes and showing one](https://raw.githubusercontent.com/senku1505/pynotes/main/docs/screenshot.png)


[Features](https://github.com/senku1505/pynotes#features) · [Tech stack](https://github.com/senku1505/pynotes#tech-stack) · [Quick start](https://github.com/senku1505/pynotes#quick-start) · [Commands](https://github.com/senku1505/pynotes#commands) · [Architecture](https://github.com/senku1505/pynotes#architecture) · [Decisions](https://github.com/senku1505/pynotes#decisions) · [Develop](https://github.com/senku1505/pynotes#develop)

## Features

- Create, edit and delete notes with titles and tags
- Filter by tag and search titles, tags and content
- Write in `$VISUAL` or `$EDITOR`, or in the terminal
- Markdown rendering in the terminal, and export to `.md` files

## Tech stack

Python, Typer, Rich, Questionary, SQLite

## Quick start

Python 3.10 or newer.

```bash
pip install pynotes-cli
pynotes new
pynotes list
```

Notes are stored in `~/.pynotes.db`. In the terminal editor, press `Alt+Enter` (or `Esc` then `Enter`) to save.

## Commands

`pynotes init` creates the database (other commands also do it). `pynotes new --no-editor` writes in the terminal.


| Command | Does |
| --- | --- |
| `pynotes list --tag work` | Notes with exactly this tag, ignoring case |
| `pynotes search milk "shopping list"` | Notes containing every term |
| `pynotes view 1` | Show a note |
| `pynotes edit 1` | Edit a note |
| `pynotes delete 1` | Delete, with confirmation (`--yes` skips it) |
| `pynotes export <folder>` | One Markdown file per note; `--force` writes into a non-empty folder |

Graphical editors need a wait flag, such as `EDITOR="code --wait"`. Use `--no-editor` to write in the terminal.

## Architecture

```mermaid
flowchart LR
    U[You] --> C[main.py: Typer commands]
    C --> P[prompts.py and editor.py]
    C --> D[db.py]
    D --> S[(~/.pynotes.db)]
    C --> R[ui.py: Rich output]
    C --> E[export.py: .md files]
```

`pynotes new` asks for a title and tags, takes the content from your editor or the terminal, inserts a row and prints its id.

## Decisions

- **SQLite.** One local file, no server, and safe writes. Export gives plain files when you want them.
- **Search in Python.** SQLite ignores case only for ASCII letters. The cost is that every note is read.
- **Never lose text.** If the editor fails, changed text is kept in a temporary file and its path is shown.
- **Upgrades.** Databases from 0.1.x get the `updated_at` column added at start.
- **Releases.** A GitHub release tests, builds and publishes to PyPI with Trusted Publishing, so no token is stored.
- **Limits.** Tags are one comma-separated column; there is no sync or encryption. Export does not remove files of deleted notes.

## Develop

```bash
git clone https://github.com/senku1505/pynotes.git && cd pynotes
pip install -e ".[dev]"
pytest
```

Tests run on Python 3.10 to 3.14 on Linux, and on macOS and Windows.

`web/` is a browser demo that runs the published package with Pyodide: `python -m http.server --directory web`. Its version is pinned in `web/app.js`; update it after a release.

## License

[MIT](https://github.com/senku1505/pynotes/blob/main/LICENSE)

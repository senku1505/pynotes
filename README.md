# Pynotes

Pynotes is a terminal tool for keeping Markdown notes in a local SQLite database.

[PyPI](https://pypi.org/project/pynotes-cli/)

![pynotes listing notes and showing one](https://raw.githubusercontent.com/senku1505/pynotes/main/docs/screenshot.png)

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

| Command | Does |
| --- | --- |
| `pynotes list --tag work` | Notes with exactly this tag, ignoring case |
| `pynotes search milk "shopping list"` | Notes containing every term |
| `pynotes view 1` | Show a note |
| `pynotes edit 1` | Edit a note |
| `pynotes delete 1` | Delete, with confirmation (`--yes` skips it) |
| `pynotes export <folder>` | One Markdown file per note; `--force` writes into a non-empty folder |

Graphical editors need a wait flag, such as `EDITOR="code --wait"`. Use `--no-editor` to write in the terminal.

## Develop

```bash
git clone https://github.com/senku1505/pynotes.git && cd pynotes
pip install -e ".[dev]"
pytest
```

`web/` is a browser demo that runs the published package with Pyodide: `python -m http.server --directory web`. Its version is pinned in `web/app.js`; update it after a release.

## License

[MIT](https://github.com/senku1505/pynotes/blob/main/LICENSE)

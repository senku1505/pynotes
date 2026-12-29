"""Runs the published pynotes package inside the browser.

The commands, database and output are the real ones. Only the prompts are
replaced: Python can't wait for typing on a web page, so when a command needs an
answer it is stopped, the page asks, and the command is run again with the
answers so far. That is safe because no pynotes command saves before its last
prompt.
"""
import contextlib
import io
import json
import os
import shlex
import sys
import types
from datetime import datetime, timedelta
from pathlib import Path

HOME = Path("/home/you")
HOME.mkdir(parents=True, exist_ok=True)
os.chdir(HOME)
os.environ.update(HOME=str(HOME), TERM="xterm-256color", FORCE_COLOR="1")

answers = []


class NeedAnswer(BaseException):
    """Not an Exception, so nothing in the command catches it by accident."""


def ask(kind, message, default=""):
    if not answers:
        raise NeedAnswer({"kind": kind, "message": message, "default": default})
    return answers.pop(0)


class Question:
    def __init__(self, message, default="", multiline=False):
        self.args = ("multiline" if multiline else "text", message, default)

    def ask(self):
        return ask(*self.args)


sys.modules["questionary"] = types.SimpleNamespace(text=Question)

import typer  # noqa: E402

from pynotes import db, main, ui  # noqa: E402


def confirm(message):
    answer = ask("confirm", f"{message} [y/N]:")
    if answer is None:
        raise typer.Abort()
    return answer.strip().lower() in ("y", "yes")


typer.confirm = confirm
command = typer.main.get_command(main.app)

HELP = """Try these:

  pynotes list                 See your notes
  pynotes view 1               Read one
  pynotes new                  Write one
  pynotes search tomatoes      Find one
  pynotes list --tag garden    Filter by tag
  pynotes edit 1               Change one
  pynotes delete 1             Remove one
  pynotes export               Save them as Markdown files
  pynotes --help               See every command

  ls, cat <file>               Look at exported files
  clear                        Clear the screen

Notes stay in this tab and disappear when you reload.
"""


def list_files(args):
    path = Path(args[0] if args else ".")
    if path.is_dir():
        for item in sorted(path.iterdir()):
            if not item.name.startswith("."):
                print(item.name + ("/" if item.is_dir() else ""))
    elif path.exists():
        print(path)
    else:
        print(f"ls: {path}: No such file or directory")
        return 1


def show_files(args):
    if not args:
        print("Usage: cat <file>")
        return 1
    for name in args:
        try:
            print(Path(name).read_text(encoding="utf-8").rstrip("\n"))
        except (OSError, UnicodeDecodeError) as error:
            print(f"cat: {name}: {getattr(error, 'strerror', None) or 'Not a text file'}")
            return 1


def execute(line):
    try:
        name, *args = shlex.split(line)
    except ValueError as error:
        print(f"Could not read that command: {error}")
        return 2
    if name == "pynotes":
        command(args, prog_name="pynotes")
        return 0
    if name in ("help", "?"):
        print(HELP, end="")
        return 0
    if name == "ls":
        return list_files(args)
    if name == "cat":
        return show_files(args)
    if name in command.commands:
        print(f"Did you mean: pynotes {line}")
    else:
        print(f"{name}: command not found. Type help to see what works here.")
    return 127


def run(line, answers_json, columns):
    """Run one line. Returns JSON: the output, and the prompt it stopped at, if any."""
    answers[:] = json.loads(answers_json)
    os.environ["COLUMNS"] = str(columns)
    ui.console.width = columns
    output = io.StringIO()
    prompt = None
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
        try:
            execute(line)
        except NeedAnswer as need:
            prompt = need.args[0]
        except SystemExit:
            pass
        except Exception as error:
            print(f"{type(error).__name__}: {error}")
    return json.dumps({"output": output.getvalue(), "prompt": prompt})


def add_samples():
    samples = [
        (6, "Welcome to pynotes", "start here", """This is the real app, running in your browser.

- Write a note with `pynotes new`
- Read one with `pynotes view 2`
- Type `help` for more

Nothing you write here leaves this tab."""),
        (3, "Tomato seedlings", "garden, spring", """Moved the tomatoes to the **south** window. Six of eight came up.

1. Water every other morning
2. Turn the tray on Sundays
3. Plant out after the last frost"""),
        (0, "Fix the [urgent] invoice bug", "work", """Totals were off by a cent. Rounding each line first fixes it:

```python
total = sum(round(line.price * line.qty, 2) for line in lines)
```"""),
    ]
    db.init_db()
    real_now = db._now
    for days, title, tags, content in samples:
        when = datetime.now() - timedelta(days=days)
        db._now = lambda: when.strftime("%Y-%m-%d %H:%M:%S")
        db.add_note(title, tags, content)
    db._now = real_now


add_samples()

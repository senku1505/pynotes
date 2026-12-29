import os
import re
import sqlite3
import sys

import pytest
from typer.testing import CliRunner

from pynotes import db, main, prompts


class Answer:
    def __init__(self, value):
        self.value = value

    def ask(self):
        return self.value


@pytest.fixture(autouse=True)
def database(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "notes.db")
    monkeypatch.delenv("VISUAL", raising=False)
    monkeypatch.delenv("EDITOR", raising=False)
    db.init_db()


@pytest.fixture
def run(monkeypatch):
    def run(*args, answers=(), input=None, code=0):
        """Run a command; each answer replies to one prompt, None meaning Ctrl+C."""
        replies = iter(answers)
        monkeypatch.setattr(prompts.questionary, "text", lambda *a, **k: Answer(next(replies)))
        result = CliRunner().invoke(main.app, list(args), input=input)
        assert result.exit_code == code, (result.output, result.exception)
        assert result.exception is None or isinstance(result.exception, SystemExit)
        assert list(replies) == [], "not every prompt was shown"
        return result.output

    return run


@pytest.fixture
def set_editor(tmp_path, monkeypatch):
    def set_editor(code):
        """Use a Python script as $EDITOR; it sees the file being edited as `path`."""
        script = tmp_path / "fake editor.py"
        script.write_text(
            f"import sys, pathlib\npath = pathlib.Path(sys.argv[1])\n{code}\n", encoding="utf-8"
        )
        monkeypatch.setenv("EDITOR", f'"{sys.executable}" "{script}"')

    return set_editor


def fields(note_id=1):
    note = db.get_note(note_id)
    return note["title"], note["tags"], note["content"]


def set_clock(monkeypatch, value):
    monkeypatch.setattr(db, "_now", lambda: value)


# Creating and editing


def test_new(run):
    run("new", answers=["Title", "a, b", "body"])
    assert fields() == ("Title", "a, b", "body")


@pytest.mark.parametrize("answers", [[None], [""], ["  "], ["T", None], ["T", "a", None]])
def test_cancelling_new_saves_nothing(run, answers):
    assert "cancelled" in run("new", answers=answers, code=1)
    assert db.get_notes() == []


def test_edit(run):
    db.add_note("Old", "a", "old")
    run("edit", "1", answers=["New", "b", "new"])
    assert fields() == ("New", "b", "new")


@pytest.mark.parametrize("answers", [[None], [""], ["T", None], ["T", "a", None]])
def test_cancelling_edit_changes_nothing(run, answers):
    db.add_note("Old", "a", "old")
    assert "cancelled" in run("edit", "1", answers=answers, code=1)
    assert fields() == ("Old", "a", "old")


@pytest.mark.parametrize("command", ["view", "edit", "delete"])
def test_missing_note_fails(run, command):
    assert "not found" in run(command, "99", code=1)


def test_oversized_id_is_rejected(run):
    run("view", "99999999999999999999", code=2)


# Display


@pytest.mark.parametrize("text", ["Fix [urgent] bug", "bad [/x] title", ":smile:"])
def test_markup_in_user_text_is_shown_literally(run, text):
    db.add_note(text, text, "body")
    assert text in run("list")
    assert run("view", "1").count(text) == 2
    assert text in run("edit", "1", answers=[None], code=1)
    assert text in run("delete", "1", "--yes")


# Listing and searching


def test_list_is_newest_first(run):
    db.add_note("First", "", "")
    db.add_note("Second", "", "")
    output = run("list")
    assert output.index("Second") < output.index("First")


@pytest.mark.parametrize(
    "tag, ids",
    [("work", [2]), ("WORK", [2]), (" home ", [2]), ("homework", [1]), ("%", []), ("", [2, 1])],
)
def test_tag_filter_matches_whole_tags(tag, ids):
    db.add_note("One", "homework", "")
    db.add_note("Two", "Work, home", "")
    assert [note["id"] for note in db.get_notes(tag)] == ids


@pytest.mark.parametrize(
    "terms, found",
    [
        (["groceries"], True),
        (["MILK"], True),
        (["errand"], True),
        (["été"], True),
        (["milk", "groceries"], True),
        (["milk", "absent"], False),
        (["buy milk"], True),
        (["milk buy"], False),
        (["100%"], True),
        (["1%0"], False),
    ],
)
def test_search(run, terms, found):
    db.add_note("Groceries", "errand", "Buy milk, 100% ÉTÉ")
    assert ("Groceries" in run("search", *terms)) == found


def test_blank_search_fails(run):
    run("search", " ", code=1)


# Deleting


def test_delete_asks_first(run):
    db.add_note("Keep", "", "")
    run("delete", "1", input="n\n", code=1)
    assert db.get_note(1)
    run("delete", "1", input="y\n")
    assert db.get_note(1) is None


def test_delete_only_removes_that_note(run):
    db.add_note("One", "", "")
    db.add_note("Two", "", "")
    run("delete", "1", "--yes")
    assert [note["title"] for note in db.get_notes()] == ["Two"]


# Dates


def test_dates(run, monkeypatch):
    set_clock(monkeypatch, "2026-01-02 03:04:05")
    db.add_note("T", "a", "body")
    assert "2026-01-02" in run("list")
    output = run("view", "1")
    assert "Created: 2026-01-02 03:04" in output
    assert "Updated" not in output

    set_clock(monkeypatch, "2026-02-03 04:05:06")
    assert "No changes" in run("edit", "1", answers=["T", "a", "body"])
    assert "Updated" not in run("view", "1")
    run("edit", "1", answers=["T", "a", "changed"])
    output = run("view", "1")
    assert "Created: 2026-01-02 03:04" in output
    assert "Updated: 2026-02-03 04:05" in output


def test_now_format():
    assert re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d", db._now())


def test_upgrades_old_database(run, tmp_path, monkeypatch):
    path = tmp_path / "old.db"
    conn = sqlite3.connect(path)
    conn.execute("""CREATE TABLE notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, tags TEXT NOT NULL,
        content TEXT NOT NULL, created_at DATE DEFAULT CURRENT_DATE)""")
    conn.execute("INSERT INTO notes VALUES (1, 'Old', 'a', 'body', '2025-05-06')")
    conn.commit()
    conn.close()
    monkeypatch.setattr(db, "DB_PATH", path)

    output = run("view", "1")
    assert "Created: 2025-05-06" in output and "Updated" not in output
    run("export", str(tmp_path / "out"))
    run("edit", "1", answers=["New", "a", "body"])
    assert "Updated" in run("view", "1")


# Editor


def test_new_with_editor(run, set_editor):
    set_editor("path.write_text('# Été\\n\\nbody\\n', encoding='utf-8')")
    run("new", answers=["T", "a"])
    assert fields() == ("T", "a", "# Été\n\nbody")


def test_edit_with_editor_starts_from_existing_content(run, set_editor):
    db.add_note("T", "a", "été")
    set_editor("path.write_bytes(path.read_bytes() + b' more')")
    run("edit", "1", answers=["T", "a"])
    assert fields() == ("T", "a", "été more")


def test_visual_wins_over_editor(run, set_editor, monkeypatch):
    set_editor("path.write_text('from visual')")
    monkeypatch.setenv("VISUAL", os.environ["EDITOR"])
    monkeypatch.setenv("EDITOR", "does-not-exist")
    run("new", answers=["T", "a"])
    assert fields() == ("T", "a", "from visual")


def test_no_editor_flag(run, set_editor):
    set_editor("sys.exit(1)")
    run("new", "--no-editor", answers=["T", "a", "typed"])
    assert fields() == ("T", "a", "typed")


def test_missing_editor_fails(run, monkeypatch):
    monkeypatch.setenv("EDITOR", "pynotes-no-such-editor")
    assert "exited with status" in run("new", answers=["T", "a"], code=1)
    assert db.get_notes() == []


@pytest.mark.parametrize(
    "code", ["path.write_text('draft'); sys.exit(1)", "path.write_bytes(b'\\xff draft')"]
)
def test_failed_edit_keeps_what_was_written(run, set_editor, tmp_path, monkeypatch, code):
    drafts = tmp_path / "drafts"
    drafts.mkdir()
    monkeypatch.setattr("tempfile.tempdir", str(drafts))
    db.add_note("T", "a", "old")
    set_editor(code)
    assert "kept in" in run("edit", "1", answers=["T", "a"], code=1)
    assert fields() == ("T", "a", "old")
    [draft] = drafts.iterdir()
    assert b"draft" in draft.read_bytes()


def test_temporary_file_is_removed(run, set_editor, tmp_path, monkeypatch):
    drafts = tmp_path / "drafts"
    drafts.mkdir()
    monkeypatch.setattr("tempfile.tempdir", str(drafts))
    set_editor("path.write_text('body')")
    run("new", answers=["T", "a"])
    assert list(drafts.iterdir()) == []


# Exporting


def test_export(run, tmp_path, monkeypatch):
    set_clock(monkeypatch, "2026-01-02 03:04:05")
    db.add_note('A/B: "Été"', "x, y,", "# Hi\n\nbody")
    db.add_note("../..", "z", "")
    out = tmp_path / "deep" / "out"
    run("export", str(out))
    assert sorted(p.name for p in out.iterdir()) == ["0001-a-b-été.md", "0002-untitled.md"]
    assert (out / "0001-a-b-été.md").read_text(encoding="utf-8") == (
        '---\nid: 1\ntitle: "A/B: \\"Été\\""\ntags: ["x", "y"]\n'
        'created: "2026-01-02 03:04:05"\nupdated: "2026-01-02 03:04:05"\n---\n\n# Hi\n\nbody\n'
    )


def test_export_by_tag(run, tmp_path):
    db.add_note("One", "work", "")
    db.add_note("Two", "homework", "")
    run("export", str(tmp_path / "out"), "--tag", "work")
    assert [p.name for p in (tmp_path / "out").iterdir()] == ["0001-one.md"]


def test_export_does_not_overwrite_without_force(run, tmp_path):
    db.add_note("One", "", "body")
    out = tmp_path / "out"
    run("export", str(out))
    (out / "0001-one.md").write_text("mine")
    assert "--force" in run("export", str(out), code=1)
    assert (out / "0001-one.md").read_text() == "mine"
    run("export", str(out), "--force")
    assert "body" in (out / "0001-one.md").read_text()


def test_export_errors(run, tmp_path):
    assert "No notes" in run("export", str(tmp_path / "out"), code=1)
    db.add_note("One", "", "")
    blocker = tmp_path / "file"
    blocker.write_text("")
    assert "Export failed" in run("export", str(blocker), code=1)

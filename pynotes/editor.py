import os
import shlex
import subprocess
import tempfile
from pathlib import Path


class EditorError(Exception):
    pass


def get_editor() -> str | None:
    for variable in ("VISUAL", "EDITOR"):
        command = os.environ.get(variable, "").strip()
        if command:
            return command
    return None


def edit_text(text: str, command: str) -> str:
    """Open text in an external editor and return the saved result."""
    fd, name = tempfile.mkstemp(prefix="pynotes-", suffix=".md")
    path = Path(name)
    original = text.encode("utf-8")
    keep = False
    try:
        with os.fdopen(fd, "wb") as file:
            file.write(original)

        # Run through the shell, like git does, so values such as "code --wait" work.
        quoted = f'"{path}"' if os.name == "nt" else shlex.quote(str(path))
        status = subprocess.run(f"{command} {quoted}", shell=True).returncode

        try:
            edited = path.read_bytes()
        except OSError as error:
            raise EditorError(f"Could not read the edited note: {error}") from error
        if status == 0 and edited == original:
            return text

        try:
            if status != 0:
                raise EditorError(f"Editor '{command}' exited with status {status}.")
            result = edited.decode("utf-8-sig")
        except (EditorError, UnicodeDecodeError) as error:
            message = (
                str(error)
                if isinstance(error, EditorError)
                else "The edited note is not valid UTF-8."
            )
            # Never throw away something the user wrote.
            if edited != original:
                keep = True
                message += f" Your text was kept in {path}"
            raise EditorError(message) from error
        # Most editors end the file with a newline that isn't part of the note.
        return result.replace("\r\n", "\n").rstrip("\n")
    finally:
        if not keep:
            path.unlink(missing_ok=True)

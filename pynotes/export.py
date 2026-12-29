import json
import re
from pathlib import Path


def _filename(note) -> str:
    slug = re.sub(r"[\W_]+", "-", note["title"].lower())[:50].strip("-")
    return f"{note['id']:04d}-{slug or 'untitled'}.md"


def _render(note) -> str:
    def quote(value: str) -> str:
        # A JSON string is also a valid YAML string.
        return json.dumps(value, ensure_ascii=False)

    tags = [tag.strip() for tag in note["tags"].split(",") if tag.strip()]
    lines = [
        "---",
        f"id: {note['id']}",
        f"title: {quote(note['title'])}",
        f"tags: [{', '.join(quote(tag) for tag in tags)}]",
        f"created: {quote(note['created_at'] or '')}",
    ]
    if note["updated_at"]:
        lines.append(f"updated: {quote(note['updated_at'])}")
    lines += ["---", "", note["content"], ""]
    return "\n".join(lines)


def export_notes(notes, directory: Path):
    """Write each note to its own Markdown file in directory."""
    directory.mkdir(parents=True, exist_ok=True)
    for note in notes:
        (directory / _filename(note)).write_text(
            _render(note), encoding="utf-8", newline="\n"
        )

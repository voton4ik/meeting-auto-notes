from __future__ import annotations

from datetime import datetime
from pathlib import Path


def build_notes_path(notes_dir: str, started_at: datetime) -> Path:
    directory = Path(notes_dir)
    directory.mkdir(parents=True, exist_ok=True)
    name = started_at.strftime("%Y-%m-%d_%H-%M_meeting.md")
    return directory / name


def save_markdown(path: Path, markdown: str) -> Path:
    path.write_text(markdown, encoding="utf-8")
    return path.resolve()


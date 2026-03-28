"""Local storage for learning session history."""

import json
from pathlib import Path

from meta_learner.models import SessionRecord


class HistoryStore:
    """Append-only session history stored as JSONL."""

    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.history_path = data_dir / "history.jsonl"

    def add(self, record: SessionRecord) -> None:
        """Append a session record."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        with open(self.history_path, "a", encoding="utf-8") as f:
            f.write(record.model_dump_json() + "\n")

    def list_recent(self, limit: int = 10) -> list[SessionRecord]:
        """Return most recent sessions, newest first."""
        if not self.history_path.exists():
            return []
        lines = self.history_path.read_text(encoding="utf-8").strip().split("\n")
        records = [SessionRecord(**json.loads(line)) for line in lines if line.strip()]
        records.reverse()
        return records[:limit]

"""Atomic JSON persistence."""
from __future__ import annotations
import json, os, tempfile
from pathlib import Path
from .exceptions import StorageError

class JsonStore:
    def __init__(self, path):
        self.path = Path(path)
    def save(self, data: dict) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=str(self.path.parent), suffix=".tmp")
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(data, fh, indent=2, ensure_ascii=False, sort_keys=True)
            os.replace(tmp, self.path)
        except OSError as e:
            raise StorageError(str(e)) from e
    def load(self) -> dict:
        if not self.path.exists():
            return {}
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            raise StorageError(f"cannot load {self.path}: {e}") from e
    def exists(self): return self.path.exists()
    def delete(self):
        if self.path.exists(): self.path.unlink()

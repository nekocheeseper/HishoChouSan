import json
import os
import pathlib
from typing import Any

from .util import Config


class Json(Config):
    def __init__(self, base_dir):
        self.base_dir = pathlib.Path(base_dir) / "config"
        self.base_dir.mkdir(parents=True, exist_ok=True)
        super().__init__()

    def load(self, file_header: str = "default"):
        path = self.base_dir / (file_header + ".json")
        if not os.path.exists(path):
            self.cache[file_header] = {}
            return
        if os.path.getsize(path) == 0:
            self.cache[file_header] = {}
            return
        with open(path, "r", encoding="utf-8") as f:
            self.cache[file_header] = json.load(f)

    def _set(self, key: str, default: Any = None, file_header: str = "default"):
        path = self.base_dir / (file_header + ".json")
        self.cache[file_header][key] = default
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.cache[file_header], f, ensure_ascii=False, indent=4)
        self.load(file_header)

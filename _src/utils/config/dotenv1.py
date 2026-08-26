import pathlib
from typing import Any

from dotenv import dotenv_values, set_key

from .util import Config


class Dotenv(Config):
    def __init__(self, base_dir):
        self.base_dir = pathlib.Path(base_dir) / "config"
        self.base_dir.mkdir(parents=True, exist_ok=True)
        super().__init__()

    def load(self, file_header: str = "default"):
        path = self.base_dir / (file_header + ".env")
        self.cache[file_header] = dotenv_values(str(path))

    def _set(self, key: str, default: Any = None, file_header: str = "default"):
        path = self.base_dir / (file_header + ".env")
        set_key(str(path), key, "" if default is None else str(default))
        self.load(file_header)

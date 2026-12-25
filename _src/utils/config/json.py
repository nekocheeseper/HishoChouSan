import json
import pathlib
import typing

from .template import Config


class Config_Json(Config):
    def __init__(self, base_dir: str | pathlib.Path) -> None:
        self.base_dir: pathlib.Path = pathlib.Path(base_dir) / "config"
        self.base_dir.mkdir(parents=True, exist_ok=True)
        super().__init__()

    def load(self, file_header: str = "default") -> None:
        path: pathlib.Path = self.base_dir / (file_header + ".json")
        if not path.exists():
            self.cache[file_header] = {}
            return
        if path.stat().st_size == 0:
            self.cache[file_header] = {}
            return
        with open(path, "r", encoding="utf-8") as f:
            self.cache[file_header] = json.load(f)

    def save(self, key: str, value: typing.Any = None, file_header: str = "default") -> None:
        path: pathlib.Path = self.base_dir / (file_header + ".json")
        self.cache[file_header][key] = value
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.cache[file_header], f, ensure_ascii=False, indent=4)
        self.load(file_header)

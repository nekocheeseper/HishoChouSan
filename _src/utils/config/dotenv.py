import pathlib
import typing

import dotenv

from .template import Config


class Config_Dotenv(Config):
    def __init__(self, base_dir: str | pathlib.Path) -> None:
        self.base_dir: pathlib.Path = pathlib.Path(base_dir) / "config"
        self.base_dir.mkdir(parents=True, exist_ok=True)
        super().__init__()

    def get(self, key: str, default: str | None = None, file_header: str = "default") -> typing.Any:
        return super().get(key, default, file_header)

    def load(self, file_header: str = "default") -> None:
        path: pathlib.Path = self.base_dir / (file_header + ".env")
        self.cache[file_header] = dotenv.dotenv_values(str(path))

    def save(self, key: str, value: str | None = None, file_header: str = "default") -> None:
        path: pathlib.Path = self.base_dir / (file_header + ".env")
        dotenv.set_key(str(path), key, "" if value is None else str(value))
        self.load(file_header)

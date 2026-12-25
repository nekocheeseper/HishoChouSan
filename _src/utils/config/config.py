import pathlib
from typing import NoReturn

from .dotenv import Config_Dotenv
from .json import Config_Json


class _Config:
    def __init__(self) -> None:
        self.base_dir: str | pathlib.Path | None = None
        self.inited = False
        self.Dotenv: Config_Dotenv
        self.Json: Config_Json

    def __getattr__(self, name: str) -> NoReturn:
        if not self.inited:
            raise RuntimeError("Config has not been initialized.")
        raise AttributeError(f"'{type(self).__name__}' object has no attribute '{name}'")

    def _load(self, base_dir: str | pathlib.Path) -> None:
        self.Dotenv = Config_Dotenv(base_dir)
        self.Json = Config_Json(base_dir)

    def init(self, base_dir: str | pathlib.Path) -> None:
        if self.inited:
            raise RuntimeError("Config has already been initialized.")
        self.base_dir = base_dir
        self._load(self.base_dir)
        self.inited = True

    def reload(self, base_dir: str | pathlib.Path | None = None) -> None:
        if not self.inited:
            raise RuntimeError("Config has not been initialized.")
        self.base_dir = base_dir if base_dir is not None else self.base_dir
        if not self.base_dir:
            raise ValueError("base_dir must not be empty.")
        self._load(self.base_dir)


Config = _Config()

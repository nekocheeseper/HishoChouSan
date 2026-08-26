from typing import Any


class Config:
    def __init__(self):
        self.cache: dict = {}

    def get(self, key: str, default: Any = None, file_header: str = "default"):
        if (not key) and (default is not None):
            return default
        if not key:
            raise ValueError("Config key cannot be empty.")
        if self.cache.get(file_header, {}).get(key) is None:
            self.load(file_header)
        value = self.cache.get(file_header, {}).get(key)
        if value is not None:
            return value
        self._set(key, default, file_header)
        return default

    def load(self, file_header: str = "default"):
        raise NotImplementedError(
            f"{self.__class__.__name__}.load() must be implemented."
        )

    def _set(self, key: str, default: Any = None, file_header: str = "default"):
        raise NotImplementedError(
            f"{self.__class__.__name__}._set() must be implemented."
        )

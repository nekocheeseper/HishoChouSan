import typing


class Config:
    def __init__(self) -> None:
        self.cache: dict[str, typing.Any] = {}

    def get(self, key: str, default: typing.Any = None, file_header: str = "default") -> typing.Any:
        if (not key) and (default is not None):
            return default
        if not key:
            raise ValueError("Config key cannot be empty.")
        if self.cache.get(file_header, {}).get(key) is None:
            self.load(file_header)
        value = self.cache.get(file_header, {}).get(key)
        if value is not None:
            return value
        self.save(key, default, file_header)
        return default

    def load(self, file_header: str = "default") -> None:
        raise NotImplementedError(f"{self.__class__.__name__}.load() must be implemented.")

    def save(self, key: str, value: typing.Any = None, file_header: str = "default") -> None:
        raise NotImplementedError(f"{self.__class__.__name__}._set() must be implemented.")

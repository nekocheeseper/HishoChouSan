import pathlib

from .json_store import JsonStore
from .store import Store


class DataManager:
    """依名稱提供 Store。要更換儲存方式時,只需要改這裡。"""

    def __init__(self, data_dir: str | pathlib.Path) -> None:
        self.data_dir: pathlib.Path = pathlib.Path(data_dir)
        self._stores: dict[str, Store] = {}

    def store(self, name: str) -> Store:
        """取得 <data_dir>/<name>.json,同一個名稱會拿到同一個 Store。"""
        if name not in self._stores:
            self._stores[name] = JsonStore(self.data_dir / f"{name}.json")
        return self._stores[name]

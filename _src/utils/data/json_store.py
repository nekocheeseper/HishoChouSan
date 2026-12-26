import copy
import json
import os
import pathlib
import time
from collections.abc import Callable
from typing import Any, cast

from .errors import DataError
from .store import Record, Store


class JsonStore(Store):
    """
    把資料存在單一 JSON 檔。第一次使用時讀取,之後每次修改都立即寫入。

    方法內刻意沒有 await,所以每個操作都不會被其他指令打斷,不需要 lock。
    同一個檔案只能有一個 JsonStore,請透過 DataManager 取得。
    """

    def __init__(self, path: str | pathlib.Path) -> None:
        self.path: pathlib.Path = pathlib.Path(path)
        self._cache: dict[str, Record] | None = None

    async def get(self, key: str | int) -> Record | None:
        return copy.deepcopy(self._load().get(str(key)))

    async def all(self) -> dict[str, Record]:
        return copy.deepcopy(self._load())

    async def set(self, key: str | int, record: Record) -> None:
        # 型別註解在執行時不會檢查;存進其他型別會讓整個檔案下次讀不出來
        if not isinstance(record, dict):  # pyright: ignore[reportUnnecessaryIsInstance]
            raise TypeError(f"record 必須是 dict,不能是 {type(record).__name__}")
        self._save({**self._load(), str(key): record})

    async def update(self, key: str | int, change: Callable[[Record], None]) -> Record:
        record: Record = copy.deepcopy(self._load().get(str(key), {}))
        change(record)
        self._save({**self._load(), str(key): record})
        # 回傳實際存進去的內容,例如 tuple 會變成 list
        return copy.deepcopy(self._load()[str(key)])

    async def delete(self, key: str | int) -> bool:
        records = dict(self._load())
        if records.pop(str(key), None) is None:
            return False
        self._save(records)
        return True

    def _load(self) -> dict[str, Record]:
        if self._cache is None:
            self._cache = self._read()
        return self._cache

    def _read(self) -> dict[str, Record]:
        if not self.path.is_file():
            return {}
        try:
            data: Any = json.loads(self.path.read_text(encoding="utf-8-sig"))
        except ValueError as e:
            raise DataError(f"{self.path.name}: 不是有效的 JSON") from e
        if not isinstance(data, dict):
            raise DataError(f"{self.path.name}: 最外層必須是物件 {{}}")
        records = cast(dict[str, Any], data)
        for key, record in records.items():
            if not isinstance(record, dict):
                raise DataError(f"{self.path.name}: '{key}' 必須是物件 {{}}")
        return records

    def _save(self, records: dict[str, Record]) -> None:
        text: str = json.dumps(records, ensure_ascii=False, indent=4)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # 先寫暫存檔再取代,避免寫到一半中斷而弄壞原本的資料
        temp = self.path.with_name(f"{self.path.name}.tmp")
        with temp.open("w", encoding="utf-8") as file:
            file.write(text)
            file.flush()
            os.fsync(file.fileno())  # 確定寫進磁碟才取代,避免斷電後留下空檔
        _replace(temp, self.path)
        # 寫入成功才更新快取;重新解析可確保內容和檔案一致
        self._cache = json.loads(text)


def _replace(source: pathlib.Path, target: pathlib.Path) -> None:
    """Windows 上防毒或同步軟體可能短暫占用檔案,所以失敗時稍等再試。"""
    for _ in range(4):
        try:
            os.replace(source, target)
            return
        except PermissionError:
            time.sleep(0.05)
    os.replace(source, target)

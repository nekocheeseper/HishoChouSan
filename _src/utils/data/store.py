from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any

type Record = dict[str, Any]


class Store(ABC):
    """
    以 key 存取資料的介面,每個 key 對應一筆 Record。

    模組只依賴這個介面,不需要知道底層是 JSON 還是 SQLite。
    取得的 Record 是複本,修改後要用 set() 或 update() 才會儲存。
    """

    @abstractmethod
    async def get(self, key: str | int) -> Record | None:
        """取得一筆資料,不存在時回傳 None。"""

    @abstractmethod
    async def all(self) -> dict[str, Record]:
        """取得全部資料。"""

    @abstractmethod
    async def set(self, key: str | int, record: Record) -> None:
        """新增或覆蓋一筆資料。"""

    @abstractmethod
    async def update(self, key: str | int, change: Callable[[Record], None]) -> Record:
        """
        讀取、修改、儲存一次完成,中途不會被其他指令插入。

        資料不存在時,change 會收到空的 Record。change 拋出例外時不會儲存。
        """

    @abstractmethod
    async def delete(self, key: str | int) -> bool:
        """刪除一筆資料,回傳是否真的有刪除。"""

from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

type Role = Literal["system", "user", "assistant"]


@dataclass(frozen=True)
class ChatMessage:
    role: Role
    content: str


class AiClient(ABC):
    """
    跟語言模型溝通的介面。模組只依賴這個介面,不需要知道背後是哪一家的 AI。

    無法回覆時都會拋出 AiError。
    """

    @abstractmethod
    async def chat(self, messages: Sequence[ChatMessage]) -> str:
        """送出對話,取得完整的回覆。"""

    @abstractmethod
    async def choose(self, messages: Sequence[ChatMessage], options: Sequence[str]) -> str:
        """讓模型從 options 裡選一個,用來做判斷。"""

    @abstractmethod
    async def close(self) -> None:
        """關閉連線。"""

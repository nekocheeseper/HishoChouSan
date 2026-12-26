from collections.abc import Sequence

from _src.utils.ai import ChatMessage
from _src.utils.data import Record, Store

# 避免幾則很長的訊息就塞滿模型能讀的長度
_MAX_CHARS: int = 4000


class ChatHistory:
    """保存每份對話最近的內容。"""

    def __init__(self, store: Store, limit: int) -> None:
        self.store = store
        self.limit = limit

    async def get(self, key: str) -> list[ChatMessage]:
        record = await self.store.get(key) or {}
        return [ChatMessage(item["role"], item["content"]) for item in record.get("messages", [])]

    async def add(self, key: str, *new: ChatMessage) -> None:
        def change(record: Record) -> None:
            messages = record.setdefault("messages", [])
            messages += [{"role": m.role, "content": m.content} for m in new]
            if len(messages) > self.limit or _chars(messages) > _MAX_CHARS:
                record["messages"] = self._trim(messages)

        await self.store.update(key, change)

    async def clear(self, key: str) -> bool:
        return await self.store.delete(key)

    def _trim(self, messages: Sequence[dict[str, str]]) -> Sequence[dict[str, str]]:
        # 一次刪到剩一半。每次只刪一點的話,開頭會一直變,模型就得常常從頭重讀
        # 盡量從別人說的話開始,而且至少留下最後兩則
        while len(messages) > 2 and (
            len(messages) > self.limit // 2
            or _chars(messages) > _MAX_CHARS // 2
            or messages[0]["role"] == "assistant"
        ):
            messages = messages[1:]
        return messages


def _chars(messages: Sequence[dict[str, str]]) -> int:
    return sum(len(message["content"]) for message in messages)

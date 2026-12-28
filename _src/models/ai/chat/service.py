import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from dataclasses import dataclass

from _src.utils.ai import AiClient, AiError, ChatMessage

from . import judge
from .history import ChatHistory
from .places import Place

_MAX_WAITING: int = 5
_GROUP_NOTE: str = "這是多人聊天,每則訊息開頭是說話者的名字。你回覆時不要在開頭加上名字。"
# 不放進設定檔,改人設時才不會不小心刪掉
_HONESTY_NOTE: str = (
    "平常不用主動提到自己是 AI。但有人認真問你是不是 AI 或機器人時要老實承認,"
    "也不要編造自己在現實生活中做過的事。"
)


class ChatBusy(Exception):
    """排隊的人太多。"""


@dataclass(frozen=True)
class Draft:
    """已經生成,但還沒送出的回覆。"""

    question: str
    answer: str
    # 對方回覆的是 bot 的哪句話,不會存檔
    replied: str = ""


class ChatService:
    def __init__(self, client: AiClient, history: ChatHistory) -> None:
        self.client = client
        self.history = history
        # 同時生成只會讓每個人都更慢,所以一次一則,其他的照順序等
        self._lock = asyncio.Lock()
        self._waiting = 0

    @property
    def busy(self) -> bool:
        return self._lock.locked() or self._waiting > 0

    # ---- 有人跟 bot 說話 ----

    async def should_reply(self, bot_name: str, text: str) -> bool:
        """被 @ 到時,判斷對方是不是真的在跟 bot 說話。"""
        async with self._turn():
            return await judge.is_addressed(self.client, bot_name, text)

    async def draft(self, place: Place, speaker: str, text: str, *, background: str = "", replied: str = "") -> Draft:
        """
        生成回覆,但不會存進紀錄;真的送出後再呼叫 save()。

        background 是頻道裡最近的聊天,只給模型參考,不會存檔。
        replied 是對方回覆的那句話,同樣不會存檔。
        """
        async with self._turn():
            question = f"{speaker}: {text}" if place.is_group else text
            asked = f"(以下是在回覆你說過的「{replied}」)\n{question}" if replied else question
            if background:
                asked = f"(頻道裡最近的聊天,供你參考:\n{background}\n)\n\n{asked}"
            messages = [_system(place), *await self.history.get(place.key), ChatMessage("user", asked)]
            return Draft(question, _clean(await self.client.chat(messages), place.bot_name), replied)

    async def save(self, place: Place, draft: Draft, sent: str) -> None:
        await self.history.add(place.key, ChatMessage("user", draft.question), ChatMessage("assistant", sent))

    # ---- 主動發言 ----

    async def wants_to_join(self, transcript: str) -> bool:
        async with self._turn():
            return await judge.wants_to_join(self.client, transcript)

    async def next_move(self, place: Place, transcript: str) -> judge.Move:
        async with self._turn():
            return await judge.next_move(self.client, place.bot_name, transcript)

    async def join_in(self, place: Place, transcript: str) -> str:
        """看完最近的聊天,想一句要說的話。"""
        async with self._turn():
            asked = (
                f"{transcript}\n\n(請以「{place.bot_name}」的身分接一句話,針對最後的話題表達看法、吐槽或反問。"
                "不要說自己有家人、寵物或做過什麼事,也不要重複說過的話。只輸出要說的內容。)"
            )
            return _clean(await self.client.chat([_system(place), ChatMessage("user", asked)]), place.bot_name)

    async def save_line(self, place: Place, sent: str) -> None:
        await self.history.add(place.key, ChatMessage("assistant", sent))

    @asynccontextmanager
    async def _turn(self) -> AsyncGenerator[None]:
        if self._waiting >= _MAX_WAITING:
            raise ChatBusy
        self._waiting += 1
        try:
            await self._lock.acquire()
        finally:
            self._waiting -= 1
        try:
            yield
        finally:
            self._lock.release()


def _system(place: Place) -> ChatMessage:
    text = f"{place.persona}\n你在這裡的名字是「{place.bot_name}」。{_HONESTY_NOTE}"
    return ChatMessage("system", text + _GROUP_NOTE if place.is_group else text)


def _clean(text: str, bot_name: str) -> str:
    """模型有時會照著提示的格式,在開頭寫自己的名字,或把整句包在引號裡。"""
    text = text.strip()
    for colon in (":", "："):
        text = text.removeprefix(f"{bot_name}{colon}").strip()
    if text.startswith("「") and text.find("」") == len(text) - 1:
        text = text[1:-1].strip()
    if not text:
        raise AiError("模型沒有回傳內容")
    return text

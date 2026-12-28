import asyncio
import time
from collections import deque

import discord

from _src.utils.ai import AiError
from _src.utils.logger import get_logger

from .approval import Approver
from .judge import Move
from .output import MENTIONS, split
from .places import Place, Places
from .service import ChatBusy, ChatService
from .settings import SpeakSettings
from .speak_config import SpeakConfig
from .topic import GuildChannel, State, Topic

log = get_logger("chat")

_MAX_LINE: int = 300
_BUSY_WAIT: float = 2


class Speaker:
    """
    主動發言。每個話題只決定一次要不要加入:

    - 加入後可以連續聊,直到話題結束
    - 不加入就整段安靜,除非有人找 bot 說話

    聽到的內容只放在記憶體,不寫進檔案或 log。
    """

    def __init__(
        self, service: ChatService, places: Places, approver: Approver, settings: SpeakSettings, config: SpeakConfig
    ) -> None:
        self.service = service
        self.places = places
        self.approver = approver
        self.settings = settings
        self.config = config
        self._topics: dict[int, Topic] = {}
        self._last_said: dict[int, float] = {}

    # ---- 記錄頻道裡發生的事。沒有開啟的頻道什麼都不記 ----

    def heard(self, channel: GuildChannel, author: str, text: str, *, answering: bool = False) -> None:
        """頻道裡有人說話。answering 代表 bot 正要直接回覆這一則,不用再另外接話。"""
        if not self.settings.active(channel.id):
            return
        topic = self._topic(channel.id)
        self._add_line(topic, author, text)
        topic.heard += 1
        if answering:
            topic.unseen = 0
            if not topic.working:
                topic.stop()
            return
        topic.unseen += 1
        self._schedule(channel, topic)

    def said(self, channel_id: int, bot_name: str, text: str) -> None:
        """bot 在頻道裡說話了,所以也算加入了話題。"""
        self._last_said[channel_id] = time.monotonic()
        if self.settings.active(channel_id):
            self._add_line(self._topic(channel_id), bot_name, text)
            self.join(channel_id)

    def join(self, channel_id: int) -> None:
        if self.settings.active(channel_id):
            self._topic(channel_id).state = State.JOINED

    def background(self, channel_id: int) -> str:
        """目前話題的內容。"""
        if not self.settings.active(channel_id):
            return ""
        return self._topic(channel_id).transcript()

    def state(self, channel_id: int) -> State | None:
        """目前話題的狀態,沒有進行中的話題時是 None。"""
        topic = self._topics.get(channel_id)
        return None if topic is None or self._expired(topic) else topic.state

    def forget(self, channel_id: int) -> None:
        """忘掉目前的話題,正在準備的發言也會取消。"""
        topic = self._topics.pop(channel_id, None)
        if topic is not None:
            topic.stop()

    def forget_all(self) -> None:
        for channel_id in list(self._topics):
            self.forget(channel_id)

    def _topic(self, channel_id: int) -> Topic:
        topic = self._topics.get(channel_id)
        if topic is None or self._expired(topic):
            if topic is not None and not topic.working:
                topic.stop()
            topic = Topic(deque(maxlen=self.config.remember), time.monotonic())
            self._topics[channel_id] = topic
        return topic

    def _expired(self, topic: Topic) -> bool:
        return time.monotonic() - topic.last_at > self.config.topic_gap

    def _is_current(self, channel_id: int, topic: Topic) -> bool:
        """話題是否還在進行。生成或等待確認時,話題可能已經結束或換了一個。"""
        return self._topics.get(channel_id) is topic and not self._expired(topic)

    @staticmethod
    def _add_line(topic: Topic, name: str, text: str) -> None:
        topic.lines.append(f"{name}: {' '.join(text.split())[:_MAX_LINE]}")
        topic.last_at = time.monotonic()

    # ---- 決定要不要說話 ----

    def _schedule(self, channel: GuildChannel, topic: Topic) -> None:
        # 正在處理時不打斷,處理完會自己再看一次新訊息
        if topic.working or topic.state is State.SITTING_OUT:
            return
        topic.stop()
        topic.task = asyncio.create_task(self._run(channel, topic))

    async def _run(self, channel: GuildChannel, topic: Topic) -> None:
        while topic.unseen and topic.state is not State.SITTING_OUT and self._is_current(channel.id, topic):
            # 等聊天停下來。等待時有新訊息會重新計時
            await asyncio.sleep(self.config.reply_delay if topic.state is State.JOINED else self.config.join_delay)
            while self.service.busy:  # 有人正在等回覆,讓他們先
                await asyncio.sleep(_BUSY_WAIT)
            if not self._is_current(channel.id, topic):
                return
            topic.working = True
            topic.unseen = 0
            try:
                await self._consider(channel, topic)
            except (AiError, ChatBusy) as e:
                log.warning("無法主動發言: %r", e)
            except discord.HTTPException:
                log.warning("無法送出主動發言", exc_info=True)
            except Exception:
                log.exception("主動發言時發生錯誤")
            finally:
                topic.working = False

    async def _consider(self, channel: GuildChannel, topic: Topic) -> None:
        place = self.places.member(channel.guild, channel.id)
        joining = topic.state is State.WATCHING
        if joining:
            if topic.heard < self.config.min_messages:
                return
            if self._cooling_down(channel.id) or not await self.service.wants_to_join(topic.transcript()):
                self._leave(channel, topic, "不加入這個話題")
                return
        else:
            move = await self.service.next_move(place, topic.transcript())
            if move is Move.LEAVE:
                self._leave(channel, topic, "話題結束,退出")
            if move is not Move.SPEAK:
                return

        text: str | None = await self.service.join_in(place, topic.transcript())
        if self.settings.confirm:
            title = f"#{channel.name} 想{'加入話題' if joining else '接話'}"
            text = await self.approver.request(
                title=title,
                context=topic.transcript(),
                draft=text,
                still_valid=lambda: self._is_current(channel.id, topic),
            )
            if text is None:
                if joining and topic.state is State.WATCHING:
                    self._leave(channel, topic, "沒有同意加入這個話題")
                return
        await self._say(channel, topic, place, text)

    async def _say(self, channel: GuildChannel, topic: Topic, place: Place, text: str) -> None:
        # 生成或等待確認時,開關可能已經被關掉
        if not self.settings.active(channel.id):
            return
        if not self._is_current(channel.id, topic):
            log.info("#%s: 話題已經結束,不送出", channel.name)
            return
        for chunk in split(text):
            await channel.send(chunk, allowed_mentions=MENTIONS)
        if topic.state is State.WATCHING:
            log.info("加入 #%s 的話題", channel.name)
        topic.state = State.JOINED
        self.said(channel.id, place.bot_name, text)
        await self.service.save_line(place, text)

    def _cooling_down(self, channel_id: int) -> bool:
        last = self._last_said.get(channel_id)
        return last is not None and time.monotonic() - last < self.config.cooldown

    @staticmethod
    def _leave(channel: GuildChannel, topic: Topic, reason: str) -> None:
        topic.state = State.SITTING_OUT
        log.info("#%s: %s", channel.name, reason)

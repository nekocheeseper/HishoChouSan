"""
跟風:重複別人的「?」或表情,以及數字接龍。

全部用固定規則判斷,不經過 AI,所以能很快接上。送出的只會是問號、表情或數字。
"""

import asyncio
import random
import re
import time
from collections import deque
from dataclasses import dataclass, field

import discord

from _src.core import Bot
from _src.utils.logger import get_logger

from .output import MENTIONS
from .settings import SpeakSettings
from .speak_config import SpeakConfig
from .topic import GuildChannel

log = get_logger("chat")

_QUESTION = re.compile(r"[?？]{1,5}")
_NUMBER = re.compile(r"0|[1-9][0-9]{0,8}")
_CUSTOM_EMOJI = re.compile(r"<a?:\w+:(\d+)>")
# 一個表情可能由好幾個字元組成,例如膚色、國旗、家庭
_PART = r"[\U0001F000-\U0001FAFF\u2300-\u23FF\u2600-\u27BF\u2B00-\u2BFF\u203C\u2049]\uFE0F?[\U0001F3FB-\U0001F3FF]?"
_EMOJI = re.compile(rf"(?:[\U0001F1E6-\U0001F1FF]{{2}}|[0-9#*]\uFE0F?\u20E3|{_PART}(?:\u200D{_PART})*)")


@dataclass(frozen=True)
class Said:
    text: str
    by_bot: bool
    at: float = field(default_factory=time.monotonic)


def next_number(recent: list[Said]) -> str | None:
    """最後兩則是連續的數字,而且最後一則不是 bot 說的,就回傳下一個數字。"""
    if len(recent) < 2 or recent[-1].by_bot:
        return None
    before, last = recent[-2].text, recent[-1].text
    if not (_NUMBER.fullmatch(before) and _NUMBER.fullmatch(last)):
        return None
    return str(int(last) + 1) if int(last) == int(before) + 1 else None


def is_repeatable(text: str) -> bool:
    """只有問號,或只有一個表情。"""
    return any(pattern.fullmatch(text) for pattern in (_QUESTION, _EMOJI, _CUSTOM_EMOJI))


class Echoer:
    def __init__(self, bot: Bot, settings: SpeakSettings, config: SpeakConfig) -> None:
        self.bot = bot
        self.settings = settings
        self.config = config
        self._recent: dict[int, deque[Said]] = {}
        self._repeated_at: dict[int, float] = {}
        self._tasks: dict[int, asyncio.Task[None]] = {}

    def heard(self, channel: GuildChannel, text: str, *, repeat: bool) -> bool:
        """
        頻道裡有人說話。回傳是否要跟風。

        repeat 是 False 時只接數字,不重複問號和表情。
        """
        # 有新訊息就代表時機變了,重新判斷
        self._cancel(channel.id)
        if not self._active(channel.id):
            return False
        recent = self._remember(channel.id, text, by_bot=False)
        answer = next_number(recent)
        if answer is None:
            if not repeat or not self._wants_to_repeat(channel.id, recent):
                return False
            answer = text
        self._tasks[channel.id] = asyncio.create_task(self._send(channel, answer, repeating=answer == text))
        return True

    def said(self, channel_id: int, text: str) -> None:
        """bot 自己說話了。"""
        if self._active(channel_id):
            self._remember(channel_id, text, by_bot=True)

    def forget(self, channel_id: int) -> None:
        self._cancel(channel_id)
        self._recent.pop(channel_id, None)

    def forget_all(self) -> None:
        for channel_id in [*self._recent]:
            self.forget(channel_id)

    def _active(self, channel_id: int) -> bool:
        return self.settings.echo and self.settings.active(channel_id)

    def _remember(self, channel_id: int, text: str, *, by_bot: bool) -> list[Said]:
        recent = self._recent.setdefault(channel_id, deque(maxlen=10))
        recent.append(Said(text, by_bot))
        return list(recent)

    def _cancel(self, channel_id: int) -> None:
        task = self._tasks.pop(channel_id, None)
        if task is not None:
            task.cancel()

    def _wants_to_repeat(self, channel_id: int, recent: list[Said]) -> bool:
        text = recent[-1].text
        if not is_repeatable(text) or not self._can_send(text):
            return False
        now = time.monotonic()
        last = self._repeated_at.get(channel_id)
        if last is not None and now - last < self.config.echo_cooldown:
            return False

        count = 0
        for said in reversed(recent):
            if said.text != text or now - said.at > self.config.topic_gap:
                # 對 bot 說的話發問號,比較像在問它,留給 AI 回答
                if said.by_bot and count == 1:
                    return False
                break
            if said.by_bot:  # 這一輪已經跟過了
                return False
            count += 1
        # 已經有人跟著發就一定跟,只有一則時看機率
        return count >= 2 or random.random() < self.config.echo_chance

    def _can_send(self, text: str) -> bool:
        """別的伺服器的自訂表情,bot 發出來只會是一串文字。"""
        custom = _CUSTOM_EMOJI.fullmatch(text)
        if custom is None:
            return True
        emoji = self.bot.get_emoji(int(custom[1]))
        return emoji is not None and emoji.is_usable()

    async def _send(self, channel: GuildChannel, text: str, *, repeating: bool) -> None:
        # 停一下比較自然,也讓別人有機會先接
        await asyncio.sleep(self.config.echo_delay)
        # 開始送出後就不能取消了,否則可能送出了卻沒有記錄
        self._tasks.pop(channel.id, None)
        if repeating:
            self._repeated_at[channel.id] = time.monotonic()
        try:
            await channel.send(text, allowed_mentions=MENTIONS)
        except discord.HTTPException:
            log.warning("無法跟風", exc_info=True)

import asyncio
from collections import deque
from dataclasses import dataclass, field
from enum import Enum
from typing import TypeIs

import discord

type GuildChannel = discord.TextChannel | discord.VoiceChannel | discord.StageChannel | discord.Thread


def is_guild_channel(channel: object) -> TypeIs[GuildChannel]:
    return isinstance(channel, (discord.TextChannel, discord.VoiceChannel, discord.StageChannel, discord.Thread))


class State(Enum):
    """bot 對一個話題的態度。"""

    WATCHING = "還沒決定要不要加入"
    JOINED = "已加入話題"
    SITTING_OUT = "這個話題不參與"


@dataclass(eq=False)
class Topic:
    """一段連續的聊天。安靜太久就算結束,之後的訊息屬於新的話題。"""

    lines: deque[str]
    last_at: float
    state: State = State.WATCHING
    # 這個話題有幾則別人的訊息,以及其中還沒看過的
    heard: int = 0
    unseen: int = 0
    # 正在判斷、生成或等待確認
    working: bool = False
    task: asyncio.Task[None] | None = field(default=None, repr=False)

    def transcript(self) -> str:
        return "\n".join(self.lines)

    def stop(self) -> None:
        if self.task is not None:
            self.task.cancel()

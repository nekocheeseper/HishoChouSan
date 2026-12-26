from dataclasses import dataclass

import discord

from _src.core import Bot

from .config import ChatConfig


@dataclass(frozen=True)
class Place:
    """在哪裡、以什麼身分聊天。同一個 key 共用一份對話紀錄。"""

    key: str
    persona: str
    bot_name: str
    is_group: bool


class Places:
    """決定要用哪個身分,以及哪一份對話紀錄。"""

    def __init__(self, bot: Bot, config: ChatConfig) -> None:
        self.bot = bot
        self.config = config

    def of(self, guild: discord.Guild | None, channel_id: int | None, user: discord.abc.User) -> Place:
        if not self.bot.is_developer(user.id):
            return self.member(guild, channel_id)
        # 秘書的對話分開存,其他人才不會問到你跟秘書說過的事
        key = f"{_key(guild, channel_id)}-{user.id}"
        return Place(key, self.config.secretary_persona, self._bot_name(guild), is_group=False)

    def member(self, guild: discord.Guild | None, channel_id: int | None) -> Place:
        """社群成員的身分。"""
        return Place(
            _key(guild, channel_id), self.config.member_persona, self._bot_name(guild), is_group=guild is not None
        )

    def _bot_name(self, guild: discord.Guild | None) -> str:
        me = guild.me if guild else self.bot.user
        return me.display_name if me else "bot"


def _key(guild: discord.Guild | None, channel_id: int | None) -> str:
    """每個頻道一份對話。私訊的頻道只屬於一個人,所以等於每人一份。"""
    return f"{'channel' if guild else 'dm'}-{channel_id}"

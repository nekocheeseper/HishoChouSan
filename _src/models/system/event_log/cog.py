import discord
from discord.ext import commands

from _src.core import Bot
from _src.utils.logger import get_logger

log = get_logger("event")


class EventLog(commands.Cog):
    """把 Discord 事件寫進 log。不需要時加入 disabled_extensions 即可。"""

    @commands.Cog.listener()
    async def on_presence_update(self, before: discord.Member, after: discord.Member) -> None:
        if before.status != after.status:
            log.info("%s 的狀態變成 %s", after.name, after.status)

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        log.info("收到 %s 的訊息", message.author)

    @commands.Cog.listener()
    async def on_reaction_add(self, reaction: discord.Reaction, user: discord.User | discord.Member) -> None:
        log.info("%s 加了反應 %s", user, reaction.emoji)

    @commands.Cog.listener()
    async def on_voice_state_update(
        self, member: discord.Member, before: discord.VoiceState, after: discord.VoiceState
    ) -> None:
        if before.channel == after.channel:
            return
        if before.channel is None:
            log.info("%s 加入語音頻道 %s", member.name, after.channel)
        elif after.channel is None:
            log.info("%s 離開語音頻道 %s", member.name, before.channel)
        else:
            log.info("%s 從語音頻道 %s 移到 %s", member.name, before.channel, after.channel)


async def setup(bot: Bot) -> None:
    await bot.add_cog(EventLog())

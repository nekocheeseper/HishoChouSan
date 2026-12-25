import time

import discord
from discord.ext import commands

from _src.utils.discord import Bot
from _src.utils.logger import Logger


class COG(commands.Cog):
    def __init__(self, bot: Bot) -> None:
        self.bot: Bot = bot
        self.log: bool = bot.struct["config"].event.event_log

    @commands.Cog.listener()
    async def on_ready(self) -> None:
        if self.bot.struct["start_time"] is not None:
            if self.log:
                Logger.event.info("Bot is ready in %.2f seconds" % (time.perf_counter() - self.bot.struct["start_time"]))
            assert self.bot.user is not None
            if self.log:
                Logger.event.info(f"Logged in as {self.bot.user} | ID: {self.bot.user.id}")
            self.bot.struct["start_time"] = None
        self.once = False

    @commands.Cog.listener()
    async def on_presence_update(self, before: discord.Member, after: discord.Member) -> None:
        if before.status != after.status:
            if self.log:
                Logger.event.info(f"{before.name}'s presence changes to : {after.status}")

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        assert isinstance(message.content, str)
        if message.content.startswith("/"):
            return
        if self.log:
            Logger.event.info(f"Message received from {message.author}")

    @commands.Cog.listener()
    async def on_reaction_add(self, reaction: discord.Reaction, user: discord.User | discord.Member) -> None:
        if self.log:
            Logger.event.info(f"Reaction added by {user}: {reaction.emoji}")

    @commands.Cog.listener()
    async def on_voice_state_update(self, member: discord.Member, before: discord.VoiceState, after: discord.VoiceState) -> None:
        if before.channel is None and after.channel is not None:
            if self.log:
                Logger.event.info(f"{member.name} joined voice channel: {after.channel}")
        elif before.channel is not None and after.channel is None:
            if self.log:
                Logger.event.info(f"{member.name} left voice channel: {before.channel}")
        elif before.channel != after.channel:
            if self.log:
                Logger.event.info(f"{member.name} moved from voice channel {before.channel} to {after.channel}")


def update() -> None:
    return

"""
Application entry.

Creates the Discord bot, registers event handlers,
and starts the application.

"""

import discord
import discord.ext.commands

from _src import core

bot = discord.ext.commands.Bot(
    command_prefix="\\", help_command=None, intents=core.intents()
)


@bot.event
async def setup_hook():
    await core.setup_hook(bot)


@bot.event
async def on_ready():
    await core.event.on_ready(bot)


@bot.event
async def on_presence_update(before, after):
    await core.event.on_presence_update(before, after, bot)


@bot.event
async def on_message(message):
    await core.event.on_message(message, bot)


@bot.event
async def on_reaction_add(reaction, user):
    await core.event.on_reaction_add(reaction, user, bot)


@bot.event
async def on_voice_state_update(member, before, after):
    await core.event.on_voice_state_update(member, before, after, bot)


@bot.command()
async def join(ctx):
    if ctx.author.voice is None:
        await ctx.send("你沒有在語音頻道裡。")
        return

    channel = ctx.author.voice.channel

    if ctx.voice_client is not None:
        await ctx.voice_client.move_to(channel)
    else:
        await channel.connect()

    await ctx.send(f"已加入 {channel.name}")


@bot.command()
async def leave(ctx):
    if ctx.voice_client is not None:
        await ctx.voice_client.disconnect()
        await ctx.send("已離開語音頻道。")


def main():
    """Initialize and run the Discord bot."""

    core.init(bot)

    token = core.utils.config.dotenv.get("TOKEN", "ENTER_YOURS_TOKEN", "TOKEN")
    if token == "ENTER_YOURS_TOKEN":
        core.start.no_config("TOKEN", "TOKEN.env")
        core.start.can_not_start = True
    if not core.start.can_start():
        return
    
    # Keep the log output format consistent.
    _Formatter = core.utils.logger.ColourFormatter()
    bot.run(token, log_formatter=_Formatter)

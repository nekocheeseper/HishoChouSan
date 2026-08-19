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


def main():
    """Initialize and run the Discord bot."""

    core.init(bot)
    # Keep the log output format consistent.
    bot.run(core.token(bot), log_formatter=core.utils.logger.ColourFormatter())

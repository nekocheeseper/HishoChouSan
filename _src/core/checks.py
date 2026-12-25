import discord
from discord import app_commands

from .bot import Bot
from .errors import NotDeveloper


def _is_developer(interaction: discord.Interaction) -> bool:
    bot = interaction.client
    if isinstance(bot, Bot) and bot.is_developer(interaction.user.id):
        return True
    raise NotDeveloper


def developer_only():
    """只允許 app.json 的 developer_ids 使用這個指令。"""
    return app_commands.check(_is_developer)

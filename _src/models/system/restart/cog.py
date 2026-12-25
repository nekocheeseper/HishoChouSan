import discord
from discord import app_commands
from discord.ext import commands

from _src.core import Bot, developer_only


class Restart(commands.Cog):
    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    @app_commands.command(description="重新啟動 bot")
    @developer_only()
    async def restart(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_message("Bot 正在重新啟動。")
        await self.bot.restart()

    @app_commands.command(description="關閉 bot")
    @developer_only()
    async def close(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_message("Bot 正在關閉。")
        await self.bot.close()


async def setup(bot: Bot) -> None:
    await bot.add_cog(Restart(bot))

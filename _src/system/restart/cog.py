import discord
from discord import app_commands
from discord.ext import commands

from _src.utils.discord import Bot


class Restart(commands.Cog):
    def __init__(self, bot: Bot):
        self.bot: Bot = bot

    @app_commands.command(name="restart")
    async def restart(self, interaction: discord.Interaction[Bot]):
        assert interaction.user is not None
        if not self.bot.developer_permissions(interaction.user.id):
            await interaction.response.send_message("你沒有權限使用這個指令。", ephemeral=True)
            return
        await interaction.response.send_message("Bot 正在重新啟動。")
        self.bot.struct["restart_requested"] = True
        await self.bot.close()

    @app_commands.command(name="close")
    async def close(self, interaction: discord.Interaction[Bot]):
        assert interaction.user is not None
        if not self.bot.developer_permissions(interaction.user.id):
            await interaction.response.send_message("你沒有權限使用這個指令。", ephemeral=True)
            return
        await interaction.response.send_message("Bot 正在關閉。")
        self.bot.struct["restart_requested"] = False
        await self.bot.close()


async def setup(bot: Bot):
    await bot.add_cog(Restart(bot))

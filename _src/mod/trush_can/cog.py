import discord
from discord import app_commands
from discord.ext import commands

from . import fishing, gacha, slot_machine


class trush_can(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="抽卡")
    async def gacha(self, interaction: discord.Interaction, 次數: str | None = None):
        count = 次數
        await gacha.gacha(interaction, count)

    @app_commands.command(name="老虎機")
    async def slot_machine(self, interaction: discord.Interaction):
        await slot_machine.slot_machine(interaction)
        

    @app_commands.command(name="釣魚")
    async def _fishing(self, interaction: discord.Interaction): 
        await fishing.fishing(interaction)


async def setup(bot):
    await bot.add_cog(trush_can(bot))

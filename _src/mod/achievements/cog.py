import math

import discord
from discord import app_commands
from discord.ext import commands

from _src.mod._mod_utils.data import data


class ProfileView(discord.ui.View):
    def __init__(self, interaction: discord.Interaction, user_data: dict):
        super().__init__(timeout=60)

        self.user_id = interaction.user.id
        self.user_data = user_data

        # 排除不想顯示的資料
        self.items = [
            (key, value)
            for key, value in user_data.items()
            if key not in ("name", "display_name")
        ]

        self.page = 0
        self.max_page = max(1, math.ceil(len(self.items) / 10))

        self.update_buttons()

    def get_message(self):
        start = self.page * 10
        end = start + 10

        lines = [
            f"## {self.user_data["display_name"]} 的個人檔案:",
            "```text"
        ]

        for key, value in self.items[start:end]:
            if isinstance(value, int):  # noqa: SIM102
                if value > 10000000: value = f"{value:.2e}"
            lines.append(f"{key:<20}\n{value:>20}")

        lines.append("")
        lines.append(f"第 {self.page + 1} / {self.max_page} 頁")
        lines.append("```\n")

        return "\n".join(lines)

    def update_buttons(self):
        self.previous.disabled = self.page == 0
        self.next.disabled = self.page >= self.max_page - 1

    async def interaction_check(self, interaction: discord.Interaction):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message(
                "這不是你的個人檔案。",
                ephemeral=True
            )
            return False

        return True

    @discord.ui.button(
        label="上一頁",
        style=discord.ButtonStyle.secondary
    )
    async def previous(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):
        self.page -= 1
        self.update_buttons()

        await interaction.response.edit_message(
            content=self.get_message(),
            view=self
        )

    @discord.ui.button(
        label="下一頁",
        style=discord.ButtonStyle.primary
    )
    async def next(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):
        self.page += 1
        self.update_buttons()

        await interaction.response.edit_message(
            content=self.get_message(),
            view=self
        )


class achievements(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="個人檔案")
    async def myself(self, interaction: discord.Interaction):

        user_id = str(interaction.user.id)

        await data.check(interaction)

        if user_id not in data.data:
            await interaction.response.send_message(
                "你還沒有個人資料。",
                ephemeral=True
            )
            return

        user_data = data.data[user_id]

        view = ProfileView(interaction, user_data)

        await interaction.response.send_message(
            content=view.get_message(),
            view=view
        )


async def setup(bot):
    await bot.add_cog(achievements(bot))
import discord
from discord import app_commands
from discord.ext import commands

from _src.mod._mod_utils.data import data


class DeleteUserDataView(discord.ui.View):
    def __init__(self, interaction: discord.Interaction, user: discord.User):
        super().__init__(timeout=60)

        self.owner_id = [interaction.user.id, interaction.guild.owner_id]
        self.user_id = str(user.id)
        self.user = user

    def get_message(self):
        return (
            "```text\n"
            "Delete User Data\n"
            "----------------\n"
            f"User         : {self.user.display_name}\n"
            f"User ID      : {self.user_id}\n"
            "\n"
            "Are you sure you want to delete this data?\n"
            "This action cannot be undone.\n"
            "```"
        )

    async def interaction_check(self, interaction: discord.Interaction):
        if interaction.user.id not in self.owner_id:
            await interaction.response.send_message("你不能這麼做!", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Application", style=discord.ButtonStyle.danger)
    async def application(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        success = await data.delete(self.user_id)

        for child in self.children:
            child.disabled = True

        if success:
            message = (
                "```text\n"
                "Delete User Data\n"
                "----------------\n"
                "Data deleted successfully.\n"
                "```"
            )
        else:
            message = (
                "```text\n"
                "Delete User Data\n"
                "----------------\n"
                "User data does not exist.\n"
                "```"
            )

        await interaction.response.edit_message(content=message, view=self)

        self.stop()

    @discord.ui.button(label="Cancellation", style=discord.ButtonStyle.secondary)
    async def cancellation(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        for child in self.children:
            child.disabled = True

        await interaction.response.edit_message(
            content=(
                "```text\nDelete User Data\n----------------\nOperation cancelled.\n```"
            ),
            view=self,
        )

        self.stop()


class _data(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="delet_user_data")
    async def delet_user_data(
        self, interaction: discord.Interaction, who: discord.Member | None = None
    ):
        user = who or interaction.user
        if interaction.guild is None:
            await interaction.response.send_message("?")
            return
        if (
            user.id != interaction.user.id
            and interaction.user.id != interaction.guild.owner_id
        ):
            await interaction.response.send_message(
                "你不能刪除其他使用者的資料。", ephemeral=True
            )
            return
        user_id = str(user.id)
        if user_id not in data.data:
            await interaction.response.send_message(
                "這個使用者沒有個人資料。", ephemeral=True
            )
            return
        view = DeleteUserDataView(interaction, user)
        await interaction.response.send_message(content=view.get_message(), view=view)

    @app_commands.command(name="set_user_data")
    async def set_data(
        self,
        interaction: discord.Interaction,
        key: str,
        value: str,
        who: discord.Member | None = None,
    ):
        if interaction.guild is None:
            await interaction.response.send_message(
                "?",
            )
            return
        user = who or interaction.user
        if interaction.user.id != interaction.guild.owner_id:
            await interaction.response.send_message(
                "你沒有權限使用這個指令。",
                ephemeral=True,
            )
            return
        user_id = str(user.id)
        if user_id not in data.data:
            await interaction.response.send_message(
                "這個使用者沒有個人資料。",
                ephemeral=True,
            )
            return
        if key not in data.data[user_id]:
            await interaction.response.send_message(
                f"不存在的資料欄位：`{key}`",
                ephemeral=True,
            )
            return
        old = data.data[user_id][key]
        data.data[user_id][key] = value
        await interaction.response.send_message(
            f"已設定 {user.display_name} 的資料："
            f"{key} : {old} -> {value}"
        )


async def setup(bot):
    await bot.add_cog(_data(bot))

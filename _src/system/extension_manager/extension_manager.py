import math

import discord

from _src.utils.discord import Bot
from _src.utils.logger import Logger


class Extension_List_View(discord.ui.View):
    def __init__(self, interaction: discord.Interaction[Bot], extensions: list[str]):
        super().__init__(timeout=60)
        self.user_id: int = interaction.user.id  # type: ignore
        self.message: discord.Message | None = None
        self.extensions: list[str] = extensions
        self.page_size: int = 10
        self.page: int = 0
        self.max_page: int = max(1, math.ceil(len(self.extensions) / self.page_size))
        self.update_buttons()

    def get_message(self) -> str:
        start: int = self.page * self.page_size
        end: int = start + self.page_size
        lines = ["**已載入的 Extension:**\n```text"]
        current_extensions = self.extensions[start:end]
        if not current_extensions:
            lines.append("(沒有已載入的 Extension)")
        else:
            lines.extend(current_extensions)
        lines.append("```")
        lines.append(f"第 {self.page + 1} / {self.max_page} 頁")
        return "\n".join(lines)

    def update_buttons(self) -> None:
        self.previous.disabled = self.page <= 0
        self.next.disabled = self.page >= self.max_page - 1

    async def on_timeout(self) -> None:
        self.previous.disabled = True
        self.next.disabled = True
        if self.message is not None:
            await self.message.edit(view=None)
        self.stop()

    @discord.ui.button(label="上一頁", style=discord.ButtonStyle.secondary)
    async def previous(self, interaction: discord.Interaction[Bot], button: discord.ui.Button["Extension_List_View"],):
        self.page = max(0, self.page - 1)
        self.update_buttons()
        await interaction.response.edit_message(content=self.get_message(), view=self)

    @discord.ui.button(label="下一頁", style=discord.ButtonStyle.primary)
    async def next(self, interaction: discord.Interaction[Bot], button: discord.ui.Button["Extension_List_View"],):
        self.page = min(self.max_page - 1, self.page + 1)
        self.update_buttons()
        await interaction.response.edit_message(content=self.get_message(), view=self)


async def extension_list(interaction: discord.Interaction[Bot], extensions: list[str]):
    view = Extension_List_View(interaction, extensions)
    await interaction.response.send_message(
        content=view.get_message(),
        view=view,
        ephemeral=False
    )
    view.message = await interaction.original_response()

async def load_extension(interaction: discord.Interaction[Bot], bot: Bot, extension_name: str):
    await interaction.response.defer(thinking=True)
    try:
        await bot.load_extension(extension_name)
        await bot.tree.sync()
        await interaction.edit_original_response(content=(f"成功載入 Extension: `{extension_name}` 。\n請按 Ctrl + R 重載或重啟應用程式。"))
        Logger.system.info(f"Extension: {extension_name} is loaded.")
    except Exception as e:
        await interaction.edit_original_response(content=(f"Extension: `{extension_name}` 載入失敗: {e} 。"))
        Logger.system.error(f"Failed to load extension : {extension_name}: {e}.")

async def unload_extension(interaction: discord.Interaction[Bot], bot: Bot, extension_name: str):
    await interaction.response.defer(thinking=True)
    try:
        await bot.unload_extension(extension_name)
        await bot.tree.sync()
        await interaction.edit_original_response(content=(f"成功卸載 Extension: `{extension_name}` 。\n請按 Ctrl + R 重載或重啟應用程式。"))
        Logger.system.info(f"Extension: {extension_name} is unloaded.")
    except Exception as e:
        await interaction.edit_original_response(content=(f"Extension: `{extension_name}` 卸載失敗: {e} 。"))
        Logger.system.error(f"Failed to unload extension : {extension_name}: {e}.")

async def reload_extension(interaction: discord.Interaction[Bot], bot: Bot, extension_name: str):
    await interaction.response.defer(thinking=True)
    # if extension_name == "_src.system.extension_manager.cog":
    #     await interaction.edit_original_response(content=("沒有辦法重載 Extension Manager。\n請用 /restart"))
    #     return
    try:
        await bot.reload_extension(extension_name)
        await bot.tree.sync()
        await interaction.edit_original_response(content=(f"成功重載 Extension: `{extension_name}` 。\n請按 Ctrl + R 重載或重啟應用程式。"))
        Logger.system.info(f"Extension: {extension_name} is reloaded.")
    except Exception as e:
        await interaction.edit_original_response(content=(f"Extension: `{extension_name}` 重載失敗: {e} 。"))
        Logger.system.error(f"Failed to reload extension : {extension_name}: {e}.")
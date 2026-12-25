from collections.abc import Awaitable, Callable

import discord
from discord import app_commands
from discord.ext import commands

from _src.core import Bot, developer_only
from _src.utils.logger import get_logger

from .service import ExtensionService
from .view import ExtensionListView

log = get_logger("extension")

SELF_NAME: str = "system.extension_manager"


class ExtensionManager(commands.GroupCog, group_name="extension", group_description="管理模組"):
    def __init__(self, bot: Bot) -> None:
        self.service = ExtensionService(bot)

    @app_commands.command(name="list", description="列出已載入的模組")
    async def list_(self, interaction: discord.Interaction) -> None:
        view = ExtensionListView(self.service.loaded())
        await interaction.response.send_message(view.content(), view=view)
        view.message = await interaction.original_response()

    @app_commands.command(description="載入模組")
    @developer_only()
    async def load(self, interaction: discord.Interaction, name: str) -> None:
        await self._run(interaction, "載入", name, self.service.load)

    @app_commands.command(description="卸載模組")
    @developer_only()
    async def unload(self, interaction: discord.Interaction, name: str) -> None:
        if name == SELF_NAME:
            await interaction.response.send_message("不能卸載模組管理員,否則就無法再載入模組。", ephemeral=True)
            return
        await self._run(interaction, "卸載", name, self.service.unload)

    @app_commands.command(description="重新載入模組")
    @developer_only()
    async def reload(self, interaction: discord.Interaction, name: str) -> None:
        await self._run(interaction, "重載", name, self.service.reload)

    @load.autocomplete("name")
    async def _unloaded_names(self, interaction: discord.Interaction, current: str) -> list[app_commands.Choice[str]]:
        return _choices(self.service.unloaded(), current)

    @unload.autocomplete("name")
    @reload.autocomplete("name")
    async def _loaded_names(self, interaction: discord.Interaction, current: str) -> list[app_commands.Choice[str]]:
        return _choices(self.service.loaded(), current)

    async def _run(self, interaction: discord.Interaction, action: str, name: str, operation: Callable[[str], Awaitable[None]]) -> None:
        await interaction.response.defer(thinking=True)
        try:
            await operation(name)
        except commands.ExtensionError as e:
            log.exception("%s失敗: %s", action, name)
            await interaction.edit_original_response(content=f"`{name}` {action}失敗: {e}"[:2000])
            return
        log.info("已%s模組: %s", action, name)
        await interaction.edit_original_response(content=f"`{name}` {action}成功。\n指令沒更新時,請按 Ctrl + R 重新整理 Discord。")


def _choices(names: list[str], current: str) -> list[app_commands.Choice[str]]:
    matched = [name for name in names if current.lower() in name.lower()]
    return [app_commands.Choice(name=name, value=name) for name in matched[:25]]


async def setup(bot: Bot) -> None:
    await bot.add_cog(ExtensionManager(bot))

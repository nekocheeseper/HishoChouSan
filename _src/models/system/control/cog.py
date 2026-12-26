from collections.abc import Awaitable, Callable

import discord
from discord import app_commands
from discord.ext import commands

from _src.core import Bot, developer_only
from _src.utils.logger import get_logger

from .service import ExtensionService
from .view import ExtensionListView

log = get_logger("system")

SELF_NAME: str = "system.control"


# 只影響指令列表的顯示,實際權限由每個指令的 @developer_only() 檢查
@app_commands.default_permissions(administrator=True)
class SystemControl(commands.GroupCog, group_name="system", group_description="管理 bot"):
    extension = app_commands.Group(name="extension", description="管理模組")

    def __init__(self, bot: Bot) -> None:
        self.bot = bot
        self.service = ExtensionService(bot)

    # ---- /system ----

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

    # ---- /system extension ----

    @extension.command(name="list", description="列出已載入的模組")
    @developer_only()
    async def list_(self, interaction: discord.Interaction) -> None:
        view = ExtensionListView(self.service.loaded())
        await interaction.response.send_message(view.content(), view=view)
        view.message = await interaction.original_response()

    @extension.command(description="載入模組")
    @developer_only()
    async def load(self, interaction: discord.Interaction, name: str) -> None:
        await self._run(interaction, "載入", name, self.service.load)

    @extension.command(description="卸載模組")
    @developer_only()
    async def unload(self, interaction: discord.Interaction, name: str) -> None:
        if name == SELF_NAME:
            await interaction.response.send_message(f"不能卸載 `{SELF_NAME}`,否則就無法再載入模組。", ephemeral=True)
            return
        await self._run(interaction, "卸載", name, self.service.unload)

    @extension.command(description="重新載入模組")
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

    async def _run(
        self,
        interaction: discord.Interaction,
        action: str,
        name: str,
        operation: Callable[[str], Awaitable[bool]],
    ) -> None:
        await interaction.response.defer(thinking=True)
        try:
            synced = await operation(name)
        except commands.ExtensionError as e:
            log.exception("%s失敗: %s", action, name)
            content = f"`{name}` {action}失敗: {e}"[:1900]
            if action == "重載" and name in self.service.unloaded():
                content += "\n模組目前沒有載入,修正後請用 `/system extension load`。"
            await interaction.edit_original_response(content=content)
            return
        log.info("已%s模組: %s", action, name)
        hint = "指令沒更新時,請按 Ctrl + R 重新整理 Discord。" if synced else "但斜線指令同步失敗,詳細原因請看 log。"
        await interaction.edit_original_response(content=f"`{name}` {action}成功。\n{hint}")


def _choices(names: list[str], current: str) -> list[app_commands.Choice[str]]:
    matched = [name for name in names if current.lower() in name.lower()]
    return [app_commands.Choice(name=name, value=name) for name in matched[:25]]


async def setup(bot: Bot) -> None:
    await bot.add_cog(SystemControl(bot))

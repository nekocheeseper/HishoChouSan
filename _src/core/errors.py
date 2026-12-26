import discord
from discord import app_commands

from _src.utils.logger import get_logger

log = get_logger("command")


class NotDeveloper(app_commands.CheckFailure):
    """使用者不是 bot 的開發者。"""


async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError) -> None:
    """所有斜線指令的錯誤都會到這裡,模組不需要自己處理。"""
    if isinstance(error, app_commands.CommandOnCooldown):
        message = f"指令冷卻中,請等 {error.retry_after:.0f} 秒。"
    elif isinstance(error, app_commands.BotMissingPermissions):
        message = f"Bot 缺少權限: {', '.join(error.missing_permissions)}"
    elif isinstance(error, app_commands.NoPrivateMessage):
        message = "這個指令只能在伺服器使用。"
    elif isinstance(error, (NotDeveloper, app_commands.MissingPermissions)):
        message = "你沒有權限使用這個指令。"
    elif isinstance(error, app_commands.CheckFailure):
        message = "你現在不能使用這個指令。"
    else:
        name = interaction.command.qualified_name if interaction.command else "?"
        log.error("指令 /%s 發生錯誤", name, exc_info=error)
        message = "執行指令時發生錯誤。"

    try:
        if interaction.response.is_done():
            await interaction.followup.send(message, ephemeral=True)
        else:
            await interaction.response.send_message(message, ephemeral=True)
    except discord.HTTPException:
        log.warning("無法回覆錯誤訊息", exc_info=True)

from typing import Literal

import discord
from discord import app_commands
from discord.ext import commands

from _src.core import developer_only

from .echo import Echoer
from .settings import SpeakSettings
from .speaker import Speaker
from .topic import is_guild_channel


# 只影響指令列表的顯示,實際權限由每個指令的 @developer_only() 檢查
@app_commands.default_permissions(administrator=True)
class Speak(commands.GroupCog, group_name="speak", group_description="主動發言的開關"):
    def __init__(self, settings: SpeakSettings, speaker: Speaker, echoer: Echoer) -> None:
        self.settings = settings
        self.speaker = speaker
        self.echoer = echoer

    @app_commands.command(description="總開關:所有頻道的主動發言")
    @app_commands.rename(switch="開關")
    @developer_only()
    async def master(self, interaction: discord.Interaction, switch: Literal["開", "關"]) -> None:
        await self.settings.set_enabled(switch == "開")
        if switch == "關":
            self.speaker.forget_all()
            self.echoer.forget_all()
        await self._show(interaction)

    @app_commands.command(description="目前頻道的主動發言")
    @app_commands.rename(switch="開關")
    @developer_only()
    async def channel(self, interaction: discord.Interaction, switch: Literal["開", "關"]) -> None:
        channel = interaction.channel
        if not is_guild_channel(channel):
            await interaction.response.send_message("請在伺服器的文字頻道使用。", ephemeral=True)
            return
        await self.settings.set_channel(channel.id, switch == "開")
        if switch == "關":
            self.speaker.forget(channel.id)
            self.echoer.forget(channel.id)
        await self._show(interaction)

    @app_commands.command(description="送出前先私訊你確認")
    @app_commands.rename(switch="開關")
    @developer_only()
    async def confirm(self, interaction: discord.Interaction, switch: Literal["開", "關"]) -> None:
        await self.settings.set_confirm(switch == "開")
        await self._show(interaction)

    @app_commands.command(description="跟風:重複「?」和表情、數字接龍")
    @app_commands.rename(switch="開關")
    @developer_only()
    async def echo(self, interaction: discord.Interaction, switch: Literal["開", "關"]) -> None:
        await self.settings.set_echo(switch == "開")
        if switch == "關":
            self.echoer.forget_all()
        await self._show(interaction)

    @app_commands.command(description="查看目前的開關和話題狀態")
    @developer_only()
    async def status(self, interaction: discord.Interaction) -> None:
        await self._show(interaction)

    async def _show(self, interaction: discord.Interaction) -> None:
        lines = [
            f"總開關:{_text(self.settings.enabled)}",
            f"送出前確認:{_text(self.settings.confirm)}",
            f"跟風:{_text(self.settings.echo)}",
        ]
        channel_id = interaction.channel_id
        if interaction.guild_id is not None and channel_id is not None:
            lines.append(f"這個頻道:{_text(channel_id in self.settings.channels)}")
            if self.settings.active(channel_id):
                state = self.speaker.state(channel_id)
                lines.append(f"目前話題:{state.value if state else '沒有進行中的話題'}")
        channels = " ".join(f"<#{channel}>" for channel in sorted(self.settings.channels))
        lines.append(f"已開啟的頻道:{channels or '無'}")
        if not interaction.client.intents.message_content:
            lines.append("⚠️ 沒有開啟 message_content intent,收不到訊息內容,所以無法主動發言。")
        await interaction.response.send_message("\n".join(lines)[:2000], ephemeral=True)


def _text(value: bool) -> str:
    return "開" if value else "關"

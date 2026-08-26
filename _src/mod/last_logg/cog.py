import asyncio
import collections
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands


class last_logger(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def output(self, interaction: discord.Interaction, context: str):
        max_length = 1900
        chunks = []
        current_chunk = ""

        for line in context.splitlines(keepends=True):
            if len(current_chunk) + len(line) > max_length:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = line
            else:
                current_chunk += line

        if current_chunk:
            chunks.append(current_chunk)

        for chunk in chunks:
            await asyncio.sleep(0.2)
            await interaction.followup.send(f"```txt\n{chunk}\n```")

    @app_commands.command(name="last_logs")
    async def last_logs(
        self,
        interaction: discord.Interaction,
        count: int = 1,
        scratch: str | None = None,
    ):
        if count > 40:
            count = 40
            await interaction.response.send_message(f"The maximum count is 40. The count has been adjusted to 40.\nFetching the last {count} logs...")
        elif count < 1:
            await interaction.response.send_message("?")
            return
        else:
            await interaction.response.send_message(f"Fetching the last {count} logs...")

        logs_dir = Path(self.bot.base_dir) / "logs"
        log_files = list(logs_dir.glob("*.log"))
        if not log_files:
            await interaction.followup.send("No log files found.")
            return
        latest_log = max(log_files, key=lambda p: p.stat().st_mtime)

        with open(latest_log, "r", encoding="utf-8") as f:  # noqa: ASYNC230
            if scratch:
                scratch = scratch.lower()
                last_logg = collections.deque(maxlen=count)
                for line in f:
                    if scratch in line.lower():
                        last_logg.append(line)
            else:
                last_logg = collections.deque(f, maxlen=count)

        logs = "".join(last_logg)
        logs = logs.strip()
        if logs:
            await self.output(interaction, logs)
        else:
            await interaction.followup.send("No logs found.")


async def setup(bot):
    await bot.add_cog(last_logger(bot))

import pathlib
import discord
from _src.utils.discord import Bot
from _src.utils.logger import Logger


class Start:
    def __init__(self):
        self.extensions: list[str] = []
        self.base_dir: pathlib.Path
        self.cog_root: list[pathlib.Path] = []

    async def setup_hook(self, bot: Bot, base_dir: str | pathlib.Path) -> None:
        self.base_dir = pathlib.Path(base_dir)
        self.discover_extensions(bot)
        Logger.start.info(f"Discovered {len(self.extensions)} Extensions.")
        for extension in self.extensions:
            try:
                await bot.load_extension(extension)
                Logger.start.info(f"Loaded Extension: {extension}.")
            except Exception as e:
                Logger.start.error(f"Failed to load Extension: {extension}: {e}.")

        synced: list[discord.app_commands.models.AppCommand] = await bot.tree.sync()
        Logger.start.info(f"Synced {len(synced)} slash commands.")

    def discover_extensions(self, bot: Bot) -> None:
        self.extensions = []
        self.cog_root = []
        for root in bot.struct["config"].start.cog_root:
            self.cog_root.append(self.base_dir / pathlib.Path(root))
        for root in self.cog_root:
            if not root.is_dir():
                continue
            for cog in root.rglob("cog.py"):
                if not cog.is_file():
                    continue
                relative_path: pathlib.Path = cog.relative_to(self.base_dir / "_src")
                module: str = ".".join(relative_path.with_suffix("").parts)
                self.extensions.append(f"_src.{module}")

from discord.ext import commands

from _src.core import Bot
from _src.core.extensions import discover, import_path


class ExtensionService:
    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    def loaded(self) -> list[str]:
        return [name for name in discover() if import_path(name) in self.bot.extensions]

    def unloaded(self) -> list[str]:
        return [name for name in discover() if import_path(name) not in self.bot.extensions]

    async def load(self, name: str) -> None:
        if name not in discover():
            raise commands.ExtensionNotFound(name)
        await self.bot.load_extension(import_path(name))
        await self.bot.tree.sync()

    async def unload(self, name: str) -> None:
        await self.bot.unload_extension(import_path(name))
        await self.bot.tree.sync()

    async def reload(self, name: str) -> None:
        await self.bot.reload_extension(import_path(name))
        await self.bot.tree.sync()

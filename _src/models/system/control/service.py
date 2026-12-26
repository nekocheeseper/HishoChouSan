import asyncio

from discord.ext import commands

from _src.core import Bot
from _src.core.extensions import discover, import_path


class ExtensionService:
    def __init__(self, bot: Bot) -> None:
        self.bot = bot
        # 同時操作同一個模組會互相破壞,所以一次只做一個
        self._lock = asyncio.Lock()

    def loaded(self) -> list[str]:
        return [name for name in discover() if import_path(name) in self.bot.extensions]

    def unloaded(self) -> list[str]:
        return [name for name in discover() if import_path(name) not in self.bot.extensions]

    # 以下方法的回傳值代表斜線指令是否同步成功

    async def load(self, name: str) -> bool:
        async with self._lock:
            if name not in discover():
                raise commands.ExtensionNotFound(name)
            await self.bot.load_extension(import_path(name))
            return await self.bot.sync_commands()

    async def unload(self, name: str) -> bool:
        async with self._lock:
            await self.bot.unload_extension(import_path(name))
            return await self.bot.sync_commands()

    async def reload(self, name: str) -> bool:
        async with self._lock:
            try:
                await self.bot.reload_extension(import_path(name))
            except commands.ExtensionError:
                raise
            except Exception as e:
                # 重載失敗後 discord.py 會改回舊版;連舊版也失敗時(例如設定檔寫錯),拋出的是原始錯誤
                raise commands.ExtensionFailed(name, e) from e
            return await self.bot.sync_commands()

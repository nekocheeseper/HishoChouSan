import pathlib
import time

import discord
from discord.ext import commands

from _src.utils.config import ConfigLoader
from _src.utils.data import DataManager
from _src.utils.logger import get_logger

from .config import AppConfig
from .errors import on_app_command_error
from .extensions import discover, import_path

log = get_logger("core")


class Bot(commands.Bot):
    def __init__(self, config: AppConfig, base_dir: pathlib.Path) -> None:
        super().__init__(
            command_prefix=commands.when_mentioned,  # 必填,但只有斜線指令,所以用不到
            intents=discord.Intents(**dict.fromkeys(config.intents, True)),
            help_command=None,
        )
        self.config = config
        self.configs = ConfigLoader(base_dir / "config")
        self.data = DataManager(base_dir / "data")
        self.restart_requested = False
        self._started_at: float | None = time.perf_counter()
        self.tree.error(on_app_command_error)

    async def setup_hook(self) -> None:
        names = discover()
        for name in self.config.disabled_extensions:
            if name not in names:
                log.warning("disabled_extensions 裡的模組不存在: %s", name)

        for name in names:
            if name in self.config.disabled_extensions:
                log.info("略過模組: %s", name)
                continue
            try:
                await self.load_extension(import_path(name))
                log.info("已載入模組: %s", name)
            except commands.ExtensionError:
                # 一個模組失敗不影響其他模組
                log.exception("模組載入失敗: %s", name)

        if self.config.sync_on_start:
            await self.sync_commands()

    async def sync_commands(self) -> bool:
        """向 Discord 同步斜線指令。失敗時只記錄,不影響 bot 運作。"""
        try:
            synced = await self.tree.sync()
        except Exception:
            log.exception("斜線指令同步失敗")
            return False
        log.info("已同步 %d 個斜線指令", len(synced))
        return True

    async def on_ready(self) -> None:
        # 重新連線時也會觸發 on_ready,只有第一次要記錄啟動時間
        if self._started_at is None:
            return
        log.info("以 %s 登入,啟動花費 %.2f 秒", self.user, time.perf_counter() - self._started_at)
        self._started_at = None

    async def on_message(self, message: discord.Message, /) -> None:
        # 預設會把訊息當成文字指令處理。這裡只用斜線指令;模組自己的 on_message 不受影響
        pass

    def is_developer(self, user_id: int) -> bool:
        return user_id in self.config.developer_ids

    async def restart(self) -> None:
        """關閉 bot,並由 launcher 重新啟動。"""
        self.restart_requested = True
        await self.close()

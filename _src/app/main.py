import pathlib
import subprocess
import sys
import time

from _src.core import core
from _src.utils.discord import Bot

print()


class Main:
    def __init__(self, base_dir: str | pathlib.Path) -> None:
        self.base_dir: pathlib.Path = pathlib.Path(base_dir)
        self.core = core.Core(self.base_dir)
        self.result: bool
        self.bot: Bot
        self.start_time: float = time.perf_counter()
        self.init()

    def init(self) -> None:
        self.result = self.core.result
        if not self.result:
            return
        self.result = self.core.init()
        if not self.result:
            return
        self.config = self.core.config.main
        self.bot = Bot(command_prefix=self.config.command_prefix, help_command=None, intents=self.core.intents)
        self.bot.struct["start_time"] = self.start_time
        self.bot.struct["restart_requested"] = False
        self.bot.struct["config"] = self.core.config
        self.bot.struct["base_dir"] = self.base_dir
        self.bot.developers_id = self.config.developers_id
        self.bot.setup_hook = self._setup_hook

    async def _setup_hook(self) -> None:
        await self.core.start.setup_hook(self.bot, self.base_dir)

    def run(self) -> None:
        self.bot.run(self.config.token, log_formatter=self.core.log_formatter)
        if self.bot.struct.get("restart_requested", False):
            subprocess.Popen([sys.executable, sys.argv[0], *sys.argv[1:]])

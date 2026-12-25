import logging
import pathlib

import discord

from _src.utils.config import Config
from _src.utils.logger import ColourFormatter
from _src.utils.logger import Logger

from . import config
from . import intents
from . import start


class Core:
    def __init__(self, base_dir: str | pathlib.Path) -> None:
        self.result: bool = False
        try:
            Config.init(str(base_dir))
            self.config: config.Core_Config = config.Core_Config()
        except Exception as e:
            print(f"Failed to Bootstrap: {e}.")
            self.result = False
            return
        try:
            Logger.init(str(base_dir), "bot", self.config.core.logger_level)
        except Exception as e:
            print(f"Failed to initialization Logger: {e}.")
        Logger.core.info("logger is ready.")
        self.log_formatter: logging.Formatter = ColourFormatter()
        self.intents: discord.Intents = intents.intents(self.config.intents.intents)
        self.start: start.Start = start.Start()
        self.result = True

    def init(self) -> bool:
        return True
        # Logger.core.critical("Core is initialization failed.")

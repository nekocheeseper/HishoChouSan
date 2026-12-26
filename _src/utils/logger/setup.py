import logging
import pathlib
import sys

from .console import supports_colour
from .formatter import ColourFormatter, PlainFormatter
from .handler import DailyFileHandler

ROOT_NAME: str = "bot"


def get_logger(name: str) -> logging.Logger:
    """取得 bot.<name>。可以在 setup_logging() 之前呼叫。"""
    return logging.getLogger(f"{ROOT_NAME}.{name}")


def setup_logging(log_dir: str | pathlib.Path, level: int | str = logging.INFO) -> None:
    """
    設定所有 log,同時輸出到終端機和檔案。

    discord.py 最低只到 INFO,因為 DEBUG 會記下訊息內文和互動 token。
    其他套件(例如 asyncio)只記錄 WARNING 以上。

    discord.py 也由這裡設定,所以啟動時要用 bot.run(token, log_handler=None)。
    """
    if isinstance(level, str):
        level = logging.getLevelNamesMapping()[level.upper()]

    console = logging.StreamHandler()
    console.setFormatter(ColourFormatter() if supports_colour(sys.stderr) else PlainFormatter())
    file = DailyFileHandler(log_dir)
    file.setFormatter(PlainFormatter())

    levels: dict[str | None, int] = {
        ROOT_NAME: level,
        "discord": max(level, logging.INFO),
        None: logging.WARNING,  # root logger
    }
    for name, logger_level in levels.items():
        logger = logging.getLogger(name)
        logger.setLevel(logger_level)
        logger.propagate = False
        for old in logger.handlers[:]:
            logger.removeHandler(old)
            old.close()
        logger.addHandler(console)
        logger.addHandler(file)

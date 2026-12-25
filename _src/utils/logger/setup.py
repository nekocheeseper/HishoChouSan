import logging
import pathlib

from .formatter import ColourFormatter, PlainFormatter
from .handler import DailyFileHandler

ROOT_NAME: str = "bot"


def get_logger(name: str) -> logging.Logger:
    """取得 bot.<name>。可以在 setup_logging() 之前呼叫。"""
    return logging.getLogger(f"{ROOT_NAME}.{name}")


def setup_logging(log_dir: str | pathlib.Path, level: int | str = logging.INFO) -> None:
    """
    設定 bot 和 discord 的 log,同時輸出到終端機和檔案。

    discord.py 也由這裡設定,所以啟動時要用 bot.run(token, log_handler=None)。
    """
    if isinstance(level, str):
        level = level.upper()

    console = logging.StreamHandler()
    console.setFormatter(ColourFormatter())
    file = DailyFileHandler(log_dir)
    file.setFormatter(PlainFormatter())

    for name in (ROOT_NAME, "discord"):
        logger = logging.getLogger(name)
        logger.setLevel(level)
        logger.propagate = False
        for old in logger.handlers[:]:
            logger.removeHandler(old)
            old.close()
        logger.addHandler(console)
        logger.addHandler(file)

import pathlib

import discord

from _src.core import AppConfig, Bot, TokenConfig
from _src.utils.config import ConfigError, ConfigLoader
from _src.utils.logger import get_logger, setup_logging

from .launcher import RESTART_CODE

log = get_logger("app")


def run(base_dir: pathlib.Path) -> int:
    """啟動 bot,直到關閉才返回。回傳值是程式的 exit code。"""
    loader = ConfigLoader(base_dir / "config")
    try:
        config = loader.json("app", AppConfig)
        secret = loader.env("TOKEN", TokenConfig)
    except ConfigError as e:
        print(f"設定錯誤: {e}")
        return 1

    setup_logging(base_dir / "logs", config.logger_level)
    bot = Bot(config, base_dir)
    try:
        bot.run(secret.token, log_handler=None)
    except discord.LoginFailure:
        log.error("登入失敗,請檢查 config/TOKEN.env 的 token。")
        return 1
    except discord.PrivilegedIntentsRequired:
        log.error("請到 Discord Developer Portal 開啟 app.json 使用的 Privileged Intents。")
        return 1
    except Exception:
        # 例如開機時還沒有網路。記進 log 檔,視窗關掉後才查得到
        log.exception("bot 意外停止")
        return 1
    return RESTART_CODE if bot.restart_requested else 0

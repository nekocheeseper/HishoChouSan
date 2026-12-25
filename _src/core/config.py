import logging
from dataclasses import dataclass, field

import discord

from _src.utils.config import ConfigError


def _default_intents() -> list[str]:
    return ["guilds", "messages", "reactions", "voice_states"]


@dataclass(frozen=True)
class AppConfig:
    """config/app.json"""

    command_prefix: str = "\\"
    logger_level: str = "INFO"
    developer_ids: list[int] = field(default_factory=list[int])
    # 要開啟的 intents,名稱與 discord.Intents 的屬性相同
    intents: list[str] = field(default_factory=_default_intents)
    # 不要載入的模組,例如 "system.event_log"
    disabled_extensions: list[str] = field(default_factory=list[str])
    # 啟動時是否向 Discord 同步斜線指令
    sync_on_start: bool = True

    def __post_init__(self) -> None:
        unknown = [name for name in self.intents if name not in discord.Intents.VALID_FLAGS]
        if unknown:
            raise ConfigError(f"app.json: 不認識的 intents: {', '.join(unknown)}")
        if self.logger_level.upper() not in logging.getLevelNamesMapping():
            raise ConfigError(f"app.json: 不認識的 logger_level: {self.logger_level}")


@dataclass(frozen=True)
class TokenConfig:
    """config/TOKEN.env"""

    token: str = field(repr=False)

import pathlib

from _src.utils.config import Config


class Core_Config:
    def __init__(self) -> None:
        self.main: Main = Main()
        self.core: Core = Core()
        self.event: Event = Event()
        self.intents: Intents = Intents()
        self.start: Start = Start()


class Main:
    def __init__(self) -> None:
        self.command_prefix = Config.Dotenv.get("command_prefix", "\\", "app")
        self.developers_id: list[int] = Config.Json.get("developers_id", [], "app")
        self.token = Config.Dotenv.get("TOKEN", "ENTER_YOURS_TOKEN", "TOKEN")
        if self.token == "ENTER_YOURS_TOKEN":
            raise ValueError("Discord bot token has not been configured")


class Core:
    def __init__(self) -> None:
        self.logger_level = Config.Dotenv.get("logger_level", "INFO", "app")


class Event:
    def __init__(self) -> None:
        self.event_log = str(Config.Dotenv.get("event_log", "True", "app")).strip().lower() == "true"


class Start:
    def __init__(self) -> None:
        cog_root: list[str] = [
            str(pathlib.Path("_src/admin")),
            str(pathlib.Path("_src/core")),
            str(pathlib.Path("_src/system")),
            str(pathlib.Path("_src/models")),
        ]
        self.cog_root = Config.Json.get("cog_root", cog_root, "app")


class Intents:
    def __init__(self) -> None:
        defult: dict[str, bool] = {
            "guilds": False,
            "members": False,
            "moderation": False,
            "bans": False,
            "emojis": False,
            "emojis_and_stickers": False,
            "expressions": False,
            "integrations": False,
            "webhooks": False,
            "invites": False,
            "voice_states": False,
            "presences": False,
            "messages": False,
            "guild_messages": False,
            "dm_messages": False,
            "reactions": False,
            "guild_reactions": False,
            "dm_reactions": False,
            "typing": False,
            "guild_typing": False,
            "dm_typing": False,
            "message_content": False,
            "guild_scheduled_events": False,
            "auto_moderation": False,
            "auto_moderation_configuration": False,
            "auto_moderation_execution": False,
            "polls": False,
            "guild_polls": False,
            "dm_polls": False,
        }
        self.intents: dict[str, bool] = defult.copy()

        for key, value in defult.items():
            raw: str = str(Config.Dotenv.get(key, str(value), "intents")).strip().lower()
            if raw not in ("true", "false"):
                raise ValueError(f"Invalid boolean value for intent '{key}': {raw}")
            self.intents[key] = raw == "true"

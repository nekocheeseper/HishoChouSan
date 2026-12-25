from typing import Any

import discord.ext.commands as commands


class Bot(commands.Bot):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.struct: dict[str, Any] = {}
        self.developers_id: list[int] = []

    def developer_permissions(self, id: int) -> bool:
        return id in self.developers_id
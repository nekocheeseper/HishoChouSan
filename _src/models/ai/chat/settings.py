from typing import Any

from _src.utils.data import Store

_KEY: str = "speak"


class SpeakSettings:
    """用指令切換的開關。讀進記憶體使用,每次修改都會存檔。"""

    def __init__(self, store: Store) -> None:
        self.store = store
        self.enabled = True
        self.confirm = True
        self.echo = True
        self.channels: set[int] = set()

    async def load(self) -> None:
        record: dict[str, Any] = await self.store.get(_KEY) or {}
        self.enabled = record.get("enabled", True)
        self.confirm = record.get("confirm", True)
        self.echo = record.get("echo", True)
        self.channels = set(record.get("channels", []))

    def active(self, channel_id: int) -> bool:
        """這個頻道現在可以主動發言嗎?"""
        return self.enabled and channel_id in self.channels

    async def set_enabled(self, value: bool) -> None:
        self.enabled = value
        await self._save()

    async def set_confirm(self, value: bool) -> None:
        self.confirm = value
        await self._save()

    async def set_echo(self, value: bool) -> None:
        self.echo = value
        await self._save()

    async def set_channel(self, channel_id: int, value: bool) -> None:
        if value:
            self.channels.add(channel_id)
        else:
            self.channels.discard(channel_id)
        await self._save()

    async def _save(self) -> None:
        await self.store.set(
            _KEY,
            {
                "enabled": self.enabled,
                "confirm": self.confirm,
                "echo": self.echo,
                "channels": sorted(self.channels),
            },
        )

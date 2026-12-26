from typing import Self

import discord

PAGE_SIZE: int = 10


class ExtensionListView(discord.ui.View):
    """可以翻頁的模組清單。"""

    def __init__(self, names: list[str]) -> None:
        super().__init__(timeout=60)
        self.pages: list[list[str]] = [names[i : i + PAGE_SIZE] for i in range(0, len(names), PAGE_SIZE)] or [[]]
        self.page: int = 0
        self.message: discord.InteractionMessage | None = None
        self._update_buttons()

    def content(self) -> str:
        names = "\n".join(self.pages[self.page]) or "(沒有已載入的模組)"
        return f"**已載入的模組:**\n```text\n{names}\n```\n第 {self.page + 1} / {len(self.pages)} 頁"

    def _update_buttons(self) -> None:
        self.previous.disabled = self.page == 0
        self.next.disabled = self.page == len(self.pages) - 1

    async def _turn(self, interaction: discord.Interaction, step: int) -> None:
        self.page = min(max(self.page + step, 0), len(self.pages) - 1)
        self._update_buttons()
        await interaction.response.edit_message(content=self.content(), view=self)

    async def on_timeout(self) -> None:
        if self.message is None:
            return
        try:
            await self.message.edit(view=None)
        except discord.HTTPException:
            pass  # 訊息可能已經被刪除

    @discord.ui.button(label="上一頁", style=discord.ButtonStyle.secondary)
    async def previous(self, interaction: discord.Interaction, button: discord.ui.Button[Self]) -> None:
        await self._turn(interaction, -1)

    @discord.ui.button(label="下一頁", style=discord.ButtonStyle.primary)
    async def next(self, interaction: discord.Interaction, button: discord.ui.Button[Self]) -> None:
        await self._turn(interaction, 1)

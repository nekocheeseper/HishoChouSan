import asyncio
from collections.abc import Callable

import discord

from _src.core import Bot
from _src.utils.logger import get_logger

log = get_logger("chat")

# 關閉時最多等幾秒,讓確認訊息的按鈕移除
_CLOSE_WAIT: float = 5


class Approver:
    """送出前先私訊開發者確認。有多位開發者時,由 developer_ids 的第一位確認。"""

    def __init__(self, bot: Bot, timeout: float) -> None:
        self.bot = bot
        self.timeout = timeout
        self._views: set[ApprovalView] = set()
        self._closed = False

    @property
    def available(self) -> bool:
        """有沒有人可以確認。"""
        return bool(self.bot.config.developer_ids)

    async def request(
        self, *, title: str, context: str, draft: str, still_valid: Callable[[], bool] = lambda: True
    ) -> str | None:
        """
        回傳確認後的內容(可能被修改過)。拒絕、逾時或無法私訊時回傳 None。

        still_valid 是 False 時代表已經太晚,按了同意也不送出。
        """
        if not self.available:
            log.warning("app.json 沒有設定 developer_ids,無法確認,所以不送出")
            return None
        if not still_valid():
            log.info("太晚了,不用再確認: %s", title)
            return None
        view = ApprovalView(draft, self.timeout, still_valid)
        embed = discord.Embed(title=title[:256], description=draft[:4000])
        embed.add_field(name="剛才的訊息", value=context[-1000:] or "(無)")
        try:
            owner_id = self.bot.config.developer_ids[0]
            owner = self.bot.get_user(owner_id) or await self.bot.fetch_user(owner_id)
            message = await owner.send(embed=embed, view=view)
        except discord.HTTPException:
            log.warning("無法私訊開發者確認,所以不送出", exc_info=True)
            return None

        self._views.add(view)
        if self._closed:  # 傳送私訊時模組被卸載了
            view.cancel()
        try:
            await view.wait()
        except asyncio.CancelledError:
            view.cancel()
            raise
        finally:
            view.stop()
            try:
                await _show_outcome(message, embed, view)
            finally:
                self._views.discard(view)
        return view.result

    async def close(self) -> None:
        """取消所有還在等待的確認,並等它們的按鈕移除,否則 bot 關閉後會留下按了沒反應的按鈕。"""
        self._closed = True
        for view in self._views:
            view.cancel()
        try:
            async with asyncio.timeout(_CLOSE_WAIT):
                while self._views:
                    await asyncio.sleep(0.05)
        except TimeoutError:
            log.warning("有 %d 則確認訊息的按鈕來不及移除", len(self._views))


async def _show_outcome(message: discord.Message, embed: discord.Embed, view: "ApprovalView") -> None:
    """移除按鈕並顯示結果。只影響顯示,失敗也不要緊。"""
    embed.description = (view.result or view.draft)[:4000]
    embed.set_footer(text=view.outcome)
    try:
        await message.edit(embed=embed, view=None)
    except Exception as e:
        log.warning("無法更新確認訊息: %r", e)


class ApprovalView(discord.ui.View):
    # 只會出現在開發者的私訊裡,所以不用檢查是誰按的

    def __init__(self, draft: str, timeout: float, still_valid: Callable[[], bool]) -> None:
        super().__init__(timeout=timeout)
        self.draft = draft
        self.still_valid = still_valid
        self.result: str | None = None
        self.outcome = "逾時,沒有送出"

    def cancel(self) -> None:
        """還沒決定的話就取消。"""
        if not self.is_finished():
            self.outcome = "已取消"
            self.stop()

    @discord.ui.button(label="送出", style=discord.ButtonStyle.success)
    async def approve(self, interaction: discord.Interaction, _: discord.ui.Button["ApprovalView"]) -> None:
        await self.decide(interaction, self.draft, "已同意")

    @discord.ui.button(label="修改", style=discord.ButtonStyle.primary)
    async def edit(self, interaction: discord.Interaction, _: discord.ui.Button["ApprovalView"]) -> None:
        await interaction.response.send_modal(EditModal(self))

    @discord.ui.button(label="不要", style=discord.ButtonStyle.secondary)
    async def reject(self, interaction: discord.Interaction, _: discord.ui.Button["ApprovalView"]) -> None:
        await self.decide(interaction, None, "沒有送出")

    async def decide(self, interaction: discord.Interaction, result: str | None, outcome: str) -> None:
        if self.is_finished():
            await interaction.response.send_message("這則已經處理過或逾時了。", ephemeral=True)
            return
        if result is not None and not self.still_valid():
            result, outcome = None, "太晚了,沒有送出"
        self.result = result
        self.outcome = outcome
        self.stop()
        await interaction.response.defer()


class EditModal(discord.ui.Modal, title="修改內容"):
    text: discord.ui.TextInput["EditModal"] = discord.ui.TextInput(
        label="要送出的內容", style=discord.TextStyle.paragraph, max_length=4000
    )

    def __init__(self, view: ApprovalView) -> None:
        super().__init__()
        self.view = view
        self.text.default = view.draft[:4000]

    async def on_submit(self, interaction: discord.Interaction) -> None:
        text = self.text.value.strip()
        if not text:
            await interaction.response.send_message("內容不能是空白。", ephemeral=True)
            return
        await self.view.decide(interaction, text, "修改後同意")

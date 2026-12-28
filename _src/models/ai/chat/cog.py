from collections.abc import Callable

import discord
from discord import app_commands
from discord.ext import commands

from _src.core import Bot
from _src.utils.ai import AiError, OllamaClient
from _src.utils.logger import get_logger

from .approval import Approver
from .config import ChatConfig
from .echo import Echoer
from .history import ChatHistory
from .output import MENTIONS, quote, split
from .places import Place, Places
from .service import ChatBusy, ChatService, Draft
from .settings import SpeakSettings
from .speak_cog import Speak
from .speak_config import SpeakConfig
from .speaker import Speaker
from .topic import State, is_guild_channel
from .trigger import detect

log = get_logger("chat")


class Chat(commands.Cog):
    """回覆跟 bot 說話的人,並把頻道裡的聊天轉給 Speaker。"""

    def __init__(
        self,
        bot: Bot,
        prefix: str,
        service: ChatService,
        places: Places,
        approver: Approver,
        settings: SpeakSettings,
        speaker: Speaker,
        echoer: Echoer,
    ) -> None:
        self.bot = bot
        self.prefix = prefix
        self.service = service
        self.places = places
        self.approver = approver
        self.settings = settings
        self.speaker = speaker
        self.echoer = echoer

    async def cog_load(self) -> None:
        if not self.bot.intents.message_content:
            log.warning("沒有開啟 message_content intent,在伺服器不能用 %s 開頭聊天,也不能主動發言", self.prefix)
        if self.settings.confirm and not self.approver.available:
            log.warning("app.json 沒有設定 developer_ids,沒有人能確認回覆,所以現在不能聊天")

    async def cog_unload(self) -> None:
        self.speaker.forget_all()
        self.echoer.forget_all()
        await self.approver.close()
        await self.service.client.close()

    # ---- 指令 ----

    @app_commands.command(description="跟我聊天")
    @app_commands.describe(message="想說的話")
    async def chat(self, interaction: discord.Interaction, message: app_commands.Range[str, 1, 2000]) -> None:
        await interaction.response.defer(thinking=True)
        user, channel = interaction.user, interaction.channel
        place = self.places.of(interaction.guild, interaction.channel_id, user)
        background = self._hear_question(channel, user, message)
        draft = await self._draft(place, user.display_name, message, background)
        # 斜線指令 15 分鐘後就不能再回覆
        text = await self._confirm(draft, user, channel, still_valid=lambda: not interaction.is_expired())
        try:
            if text is None:
                await interaction.delete_original_response()
                return
            for chunk in split(f"{quote(message)}\n{text}"):
                await interaction.followup.send(chunk, allowed_mentions=MENTIONS)
        except discord.HTTPException:
            log.warning("無法回覆 /chat,可能已經超過 15 分鐘", exc_info=True)
            return
        await self._sent(place, draft, text, user, channel)

    @app_commands.command(description="清除這裡的對話紀錄,重新開始聊天")
    async def chat_reset(self, interaction: discord.Interaction) -> None:
        guild, channel_id = interaction.guild, interaction.channel_id
        keys = {self.places.of(guild, channel_id, interaction.user).key}
        if self.bot.is_developer(interaction.user.id):
            # 開發者可以連其他人的對話一起清除
            keys.add(self.places.member(guild, channel_id).key)
        cleared = any([await self.service.history.clear(key) for key in keys])
        if channel_id is not None:
            self.speaker.forget(channel_id)
        await interaction.response.send_message("已清除對話紀錄。" if cleared else "這裡還沒有對話紀錄。")

    # ---- 訊息 ----

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        user, channel = message.author, message.channel
        if user == self.bot.user:
            self.echoer.said(channel.id, message.clean_content.strip())
        if self.bot.user is None or user.bot or message.is_system():
            return
        place = self.places.of(message.guild, channel.id, user)
        trigger = detect(message, self.prefix, self.bot.user)
        if trigger is None or not (trigger.certain or await self._should_reply(place, trigger.text)):
            text = message.clean_content.strip()
            if text and is_guild_channel(channel):
                # 不參與的話題也不跟著發問號和表情
                repeat = self.speaker.state(channel.id) is not State.SITTING_OUT
                echoing = self.echoer.heard(channel, text, repeat=repeat)
                self.speaker.heard(channel, user.display_name, text, answering=echoing)
            return

        try:
            background = self._hear_question(channel, user, trigger.text)
            async with channel.typing():
                draft = await self._draft(place, user.display_name, trigger.text, background, trigger.replied)
            text = await self._confirm(draft, user, channel)
            if text is None:
                return
            await _reply(message, text)
            await self._sent(place, draft, text, user, channel)
            if not trigger.certain:
                self.speaker.join(channel.id)
        except discord.HTTPException:
            # 例如沒有發言權限
            log.warning("無法送出聊天回覆", exc_info=True)

    async def _should_reply(self, place: Place, text: str) -> bool:
        try:
            return await self.service.should_reply(place.bot_name, text)
        except Exception as e:
            # 無法判斷時就當作要回覆,原因會由接下來的回覆告訴對方
            log.warning("無法判斷是否要回覆: %r", e)
            return True

    # ---- 回覆的每個步驟 ----

    def _hear_question(self, channel: object, user: discord.abc.User, text: str) -> str:
        """回傳這則訊息之前的聊天內容,並把這則訊息也記進話題。"""
        if not is_guild_channel(channel):
            return ""
        background = self.speaker.background(channel.id)
        # 跟秘書說的話不記進話題,社群身分才不會說出去
        if not self.bot.is_developer(user.id):
            self.speaker.heard(channel, user.display_name, text, answering=True)
        return background

    async def _draft(self, place: Place, speaker: str, text: str, background: str, replied: str = "") -> Draft | str:
        """生成回覆。失敗時回傳給使用者看的說明。"""
        if self.settings.confirm and not self.approver.available:
            return "還沒有設定 developer_ids,沒有人能確認我的回覆,所以現在不能聊天。"
        try:
            return await self.service.draft(place, speaker, text, background=background, replied=replied)
        except ChatBusy:
            return "訊息太多,我回不過來了,等一下再找我。"
        except AiError as e:
            log.error("AI 無法回覆: %s", e)
            return "我現在沒辦法回覆,等一下再找我。"
        except Exception:
            log.exception("聊天時發生錯誤")
            return "回覆時發生錯誤。"

    async def _confirm(
        self,
        draft: Draft | str,
        user: discord.abc.User,
        channel: object,
        *,
        still_valid: Callable[[], bool] = lambda: True,
    ) -> str | None:
        """回傳可以送出的內容,None 代表不要送出。秘書回覆開發者時不用確認。"""
        if isinstance(draft, str):
            return draft
        if not self.settings.confirm or self.bot.is_developer(user.id):
            return draft.answer
        where = f"#{channel.name}" if is_guild_channel(channel) else "私訊"
        title = f"{where} 想回覆 {user.display_name}"
        context = f"(回覆 bot 說的「{draft.replied}」)\n{draft.question}" if draft.replied else draft.question
        return await self.approver.request(title=title, context=context, draft=draft.answer, still_valid=still_valid)

    async def _sent(
        self, place: Place, draft: Draft | str, text: str, user: discord.abc.User, channel: object
    ) -> None:
        """送出後才記錄。錯誤說明不用記。"""
        if isinstance(draft, str):
            return
        if is_guild_channel(channel) and not self.bot.is_developer(user.id):
            self.speaker.said(channel.id, place.bot_name, text)
        await self.service.save(place, draft, text)


async def _reply(message: discord.Message, text: str) -> None:
    first, *rest = split(text)
    # 原訊息被刪掉時,仍然可以送出回覆
    reference = message.to_reference(fail_if_not_exists=False)
    await message.channel.send(first, reference=reference, allowed_mentions=MENTIONS)
    for chunk in rest:
        await message.channel.send(chunk, allowed_mentions=MENTIONS)


async def setup(bot: Bot) -> None:
    config = bot.configs.json("ai", ChatConfig)
    speak_config = bot.configs.json("speak", SpeakConfig)
    settings = SpeakSettings(bot.data.store("speak"))
    await settings.load()

    client = OllamaClient(
        host=config.host,
        model=config.model,
        context_tokens=config.context_tokens,
        max_reply_tokens=config.max_reply_tokens,
        temperature=config.temperature,
        num_thread=config.num_thread,
        keep_alive=config.keep_alive,
    )
    service = ChatService(client, ChatHistory(bot.data.store("chat"), config.history_limit))
    places = Places(bot, config)
    approver = Approver(bot, speak_config.confirm_timeout)
    speaker = Speaker(service, places, approver, settings, speak_config)
    echoer = Echoer(bot, settings, speak_config)
    await bot.add_cog(Chat(bot, config.prefix, service, places, approver, settings, speaker, echoer))
    await bot.add_cog(Speak(settings, speaker, echoer))

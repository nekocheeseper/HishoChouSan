"""判斷一則訊息是不是在跟 bot 說話。"""

from dataclasses import dataclass

import discord

# 反斜線後面接這些符號時,是 Discord 的跳脫寫法,例如 \*文字\*
_ESCAPABLE: str = "\\*_~`|>#-:<["


@dataclass(frozen=True)
class Trigger:
    text: str
    # 只是被 @ 到時是 False,要再判斷是否適合回覆
    certain: bool


def detect(message: discord.Message, prefix: str, me: discord.abc.User) -> Trigger | None:
    """取出要給 AI 的文字。跟 bot 無關時回傳 None。"""
    if message.author.bot or message.is_system():
        return None

    # clean_content 會把 <@123> 換成看得懂的名字
    text = message.clean_content
    if _has_prefix(message.content, prefix):
        text, certain = text.removeprefix(prefix), True
    elif message.guild is None:
        certain = True
    elif me in message.mentions:
        certain = False
    else:
        return None

    text = text.strip()
    return Trigger(text, certain) if text else None


def _has_prefix(content: str, prefix: str) -> bool:
    if not content.startswith(prefix):
        return False
    return prefix != "\\" or content[1:2] not in tuple(_ESCAPABLE)

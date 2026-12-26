import discord

_MAX_LENGTH: int = 2000
# AI 寫出 @everyone 或 @某人 時不要真的通知
MENTIONS = discord.AllowedMentions(everyone=False, users=False, roles=False, replied_user=True)


def quote(text: str) -> str:
    """斜線指令不會顯示使用者輸入的內容,所以引用在回覆上方。"""
    line = " ".join(text.split())
    return f"> {line[:200]}{'…' if len(line) > 200 else ''}"


def split(text: str) -> list[str]:
    """切成 Discord 放得下的長度,盡量切在換行處。"""
    chunks: list[str] = []
    text = text.strip()
    while len(text) > _MAX_LENGTH:
        cut = text.rfind("\n", _MAX_LENGTH // 2, _MAX_LENGTH)
        if cut == -1:
            cut = _MAX_LENGTH
        chunks.append(text[:cut].rstrip())
        text = text[cut:].lstrip()
    if text:
        chunks.append(text)
    return chunks

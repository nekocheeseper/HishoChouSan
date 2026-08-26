import copy
import re

from _src.mod._mod_utils import ollama

system_prompt = "你的名字是'小豹'。\n回覆請使用繁體中文。\n回覆風格為友善但不直接幫助，偶爾在條件允許的情況下會發簡短的吐槽。\n回覆請不要超過三句話。\n請儘可能的像人，不要有工具感。\n請先思考並推理目前的聊天狀態，將最終結果(也就是真正要說的話)放在「」中。如果你無法回答或不知道怎麼回答，請不要輸出「」。"
help_prompt = "輸入 \\ 來開始對話。"


def personality_correction(text: str | None) -> list[str | None, str | None]:
    suffix: str = "喵"
    targets: str = "，。？！"
    if not text:
        return [None, None]
    cleaned = re.sub(r"[\U00010000-\U0010ffff]", "", text)
    pattern = f"([{targets}])"
    result = re.sub(pattern, rf"{suffix}\1", cleaned)
    return [cleaned, result]


def catch_content(text: str | None) -> str | None:
    if not text:
        return None
    match = re.findall(r"「(.*?)」", text, re.DOTALL)
    return match[-1] if match else None


async def chat(ctx, ai):
    message = ctx.message.content[1:]
    flow = ctx.message.id
    async with ctx.typing():
        session = str(ctx.author.id)
        if session not in ai.context:
            ai.context[session] = ollama.Context()
            ai.context[session].system = system_prompt
        context = ai.context[session]
        context.user[flow] = message
        try:
            response = await ai.chat(session)
            response1 = copy.deepcopy(response)
            response = catch_content(response)
            if not response:
                response = await ai.chat(session)
                response1 = copy.deepcopy(response)
                response = catch_content(response)
            if not response:
                return "(小豹不想回覆你...)"
        except Exception as e:  # noqa: BLE001
            return str(e)
        response = personality_correction(response)
        context.assistant[flow] = response1

        if (len(context.user) > 20) or (len(context.assistant) > 20):
            oldest = min(set(context.user) | set(context.assistant))
            context.user.pop(oldest, None)
            context.assistant.pop(oldest, None)
        return response[1]

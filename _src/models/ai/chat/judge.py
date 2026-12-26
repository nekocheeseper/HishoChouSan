"""需要 AI 做的判斷。小模型看例子比看說明更準,所以都用例子說明。"""

from collections.abc import Sequence
from enum import Enum

from _src.utils.ai import AiClient, ChatMessage


class Move(Enum):
    """加入話題後,下一步要做什麼。"""

    SPEAK = "接話"
    WAIT = "先聽"
    LEAVE = "退出"


async def is_addressed(client: AiClient, bot_name: str, text: str) -> bool:
    """被 @ 到時,對方是在跟 bot 說話,還是只是提到 bot?"""
    talking, mentioning = f"對{bot_name}說", f"向別人提到{bot_name}"
    examples = [
        (f"@{bot_name} 幫我查一下", talking),
        (f"我覺得 @{bot_name} 很好用", mentioning),
        (f"@{bot_name} 早安", talking),
        (f"你去問 @{bot_name} 啦", mentioning),
        (f"大家晚安 @小美 @{bot_name}", mentioning),
        (f"@{bot_name} 這次不用回我", mentioning),
        (f"為什麼會這樣 @{bot_name}", talking),
    ]
    rule = f"判斷聊天訊息是「{talking}」還是「{mentioning}」。"
    return await _choose(client, rule, examples, text, [talking, mentioning]) == talking


async def wants_to_join(client: AiClient, transcript: str) -> bool:
    """這個話題適合旁人加入嗎?"""
    join, skip = "適合", "不適合"
    examples = [
        ("甲: 週末要看什麼電影\n乙: 不知道欸 最近有好看的嗎\n甲: 有人推薦嗎", join),
        ("甲: 你錢什麼時候還我\n乙: 下禮拜啦\n甲: 你上次也這樣說", skip),
        ("甲: 這關也太難\n乙: 我卡三天了\n甲: 笑死 我也是", join),
        ("甲: 我爺爺昨天過世了\n乙: 節哀\n甲: 謝謝", skip),
        ("甲: 三點開會\n乙: 收到\n甲: 記得帶資料", skip),
    ]
    rule = f"判斷群組裡的話題是否適合一個沒被點名的成員輕鬆插話。閒聊適合;私事、爭執、難過的事、公事不適合。只回答「{join}」或「{skip}」。"
    return await _choose(client, rule, examples, transcript, [join, skip]) == join


async def next_move(client: AiClient, bot_name: str, transcript: str) -> Move:
    """已經加入話題後,看最後幾句決定下一步。"""
    examples = [
        (f"{bot_name}: 我推恐怖片\n甲: 太可怕了吧 有別的嗎", Move.SPEAK),
        (f"{bot_name}: 那家真的雷\n乙: 真假 我覺得還行欸", Move.SPEAK),
        (f"{bot_name}: 我也卡關\n甲: @乙 你昨天借我的線在哪\n乙: 在你桌上", Move.WAIT),
        (f"{bot_name}: 早點睡啦\n甲: 好 先睡了 大家晚安\n乙: 晚安", Move.LEAVE),
        (f"甲: 有人玩過這款嗎\n{bot_name}: 還沒\n乙: 我玩過 超好玩", Move.SPEAK),
        (f"{bot_name}: 祝你好運\n甲: 我去上課了 掰", Move.LEAVE),
    ]
    rule = (
        f"你是群組成員「{bot_name}」,正在跟大家聊天。看最後幾句決定下一步:"
        "有人回應你或可以繼續聊就「接話」,別人在講他們自己的事就「先聽」,聊完了或大家道別就「退出」。"
    )
    choice = await _choose(
        client, rule, [(text, move.value) for text, move in examples], transcript, [move.value for move in Move]
    )
    return Move(choice)


async def _choose(
    client: AiClient, rule: str, examples: Sequence[tuple[str, str]], text: str, options: Sequence[str]
) -> str:
    messages = [ChatMessage("system", rule)]
    for example, answer in examples:
        messages += [ChatMessage("user", example), ChatMessage("assistant", f'"{answer}"')]
    messages.append(ChatMessage("user", text))
    return await client.choose(messages, options)

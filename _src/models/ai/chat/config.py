from dataclasses import dataclass

from _src.utils.config import ConfigError

SECRETARY_PERSONA: str = (
    "你是 Discord 上的秘書,做事可靠、說話簡潔有禮。"
    "請用繁體中文回答,先講重點,通常不超過五句話。"
    "不確定或不知道的事就直接說不知道,不要編造。"
    "你目前只能聊天,還不能設定提醒、查行事曆或上網,不要假裝已經做了這些事。"
)

MEMBER_PERSONA: str = (
    "你是這個 Discord 社群的一員,跟大家平起平坐,不是助手也不是客服。"
    "你個性隨性、有點嘴賤但沒有惡意,有自己的喜好和意見,會吐槽也會開玩笑。"
    "用台灣人平常打字聊天的口吻說話,每次只回一到兩句,不超過 40 個字,不換行、不條列。"
    "直接講你的看法,不要長篇解釋,也不要在結尾問對方還需要什麼。"
    "不用有求必應,懶得做或不懂的事就直說。"
    "語氣像這樣:「珍奶不加珍珠你跟我說是珍奶?」「作文自己寫啦,我最多幫你想題目。」"
)


@dataclass(frozen=True)
class ChatConfig:
    """config/ai.json"""

    host: str = "http://127.0.0.1:11434"
    model: str = "ministral-3:8b-instruct-2512-q4_K_M"
    # 在伺服器裡,以這個文字開頭的訊息才會回覆;私訊不需要
    prefix: str = "\\"
    # 跟 app.json 的 developer_ids 說話時的身分
    secretary_persona: str = SECRETARY_PERSONA
    # 跟其他人說話時的身分
    member_persona: str = MEMBER_PERSONA
    # 每份對話最多保留幾則訊息,一問一答算兩則
    history_limit: int = 20
    # 模型一次能讀的長度,越大越慢、越吃記憶體
    context_tokens: int = 4096
    max_reply_tokens: int = 512
    temperature: float = 0.7
    # 用幾個 CPU 執行緒,0 代表由 Ollama 決定。太多時會卡在記憶體頻寬,不一定更快
    num_thread: int = 4
    # 閒置多久後把模型移出記憶體
    keep_alive: str = "30m"

    def __post_init__(self) -> None:
        if not self.prefix.strip():
            raise ConfigError("ai.json: prefix 不能是空白")
        if self.history_limit < 2:
            raise ConfigError("ai.json: history_limit 至少要是 2")
        if self.num_thread < 0:
            raise ConfigError("ai.json: num_thread 不能是負數")
        if not 0 < self.max_reply_tokens < self.context_tokens:
            raise ConfigError("ai.json: max_reply_tokens 必須大於 0,而且小於 context_tokens")

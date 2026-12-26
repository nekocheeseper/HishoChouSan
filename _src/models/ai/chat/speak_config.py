from dataclasses import dataclass

from _src.utils.config import ConfigError


@dataclass(frozen=True)
class SpeakConfig:
    """config/speak.json,時間單位都是秒"""

    # 安靜多久算話題結束
    topic_gap: float = 300
    # 新話題至少要有幾則訊息,才判斷要不要加入
    min_messages: int = 3
    # 判斷要不要加入前,先等聊天停下來多久
    join_delay: float = 20
    # 加入後,對方停下來多久才接話
    reply_delay: float = 8
    # 上次說話後多久內,不會主動加入新的話題
    cooldown: float = 600
    # 記得最近幾則訊息,只放在記憶體
    remember: int = 15
    # 多久沒確認就取消
    confirm_timeout: float = 600
    # 只有一個人發「?」或表情時,跟著發的機率(0 到 1)。兩則以上一定跟
    echo_chance: float = 0.5
    # 跟著發之後,多久內不再跟。不影響數字接龍
    echo_cooldown: float = 60
    # 跟風前先等多久
    echo_delay: float = 2

    def __post_init__(self) -> None:
        if self.min_messages < 1 or self.remember < self.min_messages:
            raise ConfigError("speak.json: min_messages 至少要是 1,而且不能大於 remember")
        if min(self.join_delay, self.reply_delay, self.cooldown, self.echo_cooldown, self.echo_delay) < 0:
            raise ConfigError("speak.json: 時間不能是負數")
        if self.topic_gap <= max(self.join_delay, self.reply_delay):
            raise ConfigError("speak.json: topic_gap 必須大於 join_delay 和 reply_delay")
        if not 0 <= self.echo_chance <= 1:
            raise ConfigError("speak.json: echo_chance 必須在 0 到 1 之間")
        if self.confirm_timeout <= 0:
            raise ConfigError("speak.json: confirm_timeout 必須大於 0")

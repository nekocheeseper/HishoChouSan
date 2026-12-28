# HishoChouSan

[English](../README.md) | 繁體中文

用 [discord.py](https://github.com/Rapptz/discord.py) 寫成的模組化 Discord bot。
設定、log、資料儲存、模組載入和錯誤處理都由核心負責，每個功能只要專心寫在自己的模組裡。

## 目前狀態

還在早期開發。專案在 0.5.0 從頭重寫，0.6.0 加回了 AI 聊天，詳見[更新日誌](CHANGELOG.zh-TW.md)。

## 功能

- **AI 聊天**：用 `\`、`/chat`、@ 或私訊，跟本機的 [Ollama](https://ollama.com/) 模型聊天。
  bot 對開發者是秘書，對其他人則是社群的一員。
- **主動發言**：在你選的頻道，bot 會自己加入話題，聊到結束為止。每句話送出前都可以先給你確認。
- **自動載入模組**：啟動時自動載入 `_src/models/` 底下的模組，其中一個壞掉也不會影響其他模組。
- **在 Discord 裡管理**：用 `/system` 載入、卸載和重新載入模組，或是重啟、關閉 bot。
- **會檢查的設定檔**：第一次執行時自動產生設定檔，每次讀取都會檢查內容。已經存在的檔案不會被覆蓋。
- **資料儲存**：簡單的 `Store` 介面，資料存成 JSON 檔。寫到一半中斷，也不會弄壞原本的資料。
- **Log**：終端機有彩色輸出，`logs/` 裡每天一個檔案，也包含 discord.py 的 log 和其他套件的警告。
- **統一處理錯誤**：斜線指令出錯時由核心回覆並記錄，模組不用自己處理。
- **事件記錄**：記錄誰傳了訊息（不含內容）、反應、狀態變化和語音頻道移動。

## 需求

- Python 3.13 以上（`run.bat` 指向 Python 3.13）
- [discord.py](https://pypi.org/project/discord.py/)
- [python-dotenv](https://pypi.org/project/python-dotenv/)
- AI 聊天需要 [ollama](https://pypi.org/project/ollama/)（Python 套件），以及執行中的 [Ollama](https://ollama.com/) 和下載好的模型。
  不需要的話，把 `"ai.chat"` 加進 `disabled_extensions`。

## 安裝

```bash
git clone https://github.com/nekocheeseper/HishoChouSan.git
cd HishoChouSan
pip install discord.py python-dotenv ollama
```

要用 AI 聊天的話，還要下載預設的模型，或在 `config/ai.json` 改成別的模型：

```bash
ollama pull ministral-3:8b-instruct-2512-q4_K_M
```

## 設定

先執行一次 bot，它會產生 `config/app.json` 和 `config/TOKEN.env`，然後停下來請你填 token。

### `config/TOKEN.env`

把 [Discord Developer Portal](https://discord.com/developers/applications) 的 bot token 填在這裡：

```env
TOKEN='your-bot-token'
```

### `config/app.json`

預設內容如下：

```json
{
    "logger_level": "INFO",
    "developer_ids": [],
    "intents": ["guilds", "messages", "reactions", "voice_states"],
    "disabled_extensions": [],
    "sync_on_start": true
}
```

| 欄位 | 說明 |
| --- | --- |
| `logger_level` | Log 等級：`DEBUG`、`INFO`、`WARNING`、`ERROR` 或 `CRITICAL`。discord.py 的 log 最低只到 `INFO`。 |
| `developer_ids` | 可以使用開發者指令的 Discord 使用者 ID。第一位也負責確認 AI 聊天的回覆。 |
| `intents` | 要開啟的 Gateway intents，名稱與 `discord.Intents` 的屬性相同。 |
| `disabled_extensions` | 啟動時要略過的模組，例如 `"system.event_log"`。 |
| `sync_on_start` | 啟動時是否向 Discord 同步斜線指令。 |

`presences`、`members` 和 `message_content` 屬於 Privileged Intents，在 Developer Portal 也要開啟，否則 bot 無法啟動。
例如要記錄狀態變化，就得同時開啟 `presences` 和 `members`。

### `config/ai.json`

第一次載入 `ai.chat` 模組時建立。

| 欄位 | 預設值 | 說明 |
| --- | --- | --- |
| `host` | `http://127.0.0.1:11434` | Ollama 伺服器的位址。 |
| `model` | `ministral-3:8b-instruct-2512-q4_K_M` | Ollama 的模型名稱，與 `ollama list` 顯示的相同。 |
| `prefix` | `\` | 在伺服器裡，以這個文字開頭的訊息會當成聊天。私訊不需要。 |
| `secretary_persona` | （中文人設） | 跟 `developer_ids` 裡的使用者說話時的身分。 |
| `member_persona` | （中文人設） | 跟其他人說話時的身分。 |
| `history_limit` | `20` | 每份對話保留幾則訊息。超過時會刪掉較舊的一半。 |
| `context_tokens` | `4096` | 模型一次能讀的長度。越大越慢，也越吃記憶體。 |
| `max_reply_tokens` | `512` | 一則回覆的最大長度。 |
| `temperature` | `0.7` | 越高越有變化，越低越穩定。 |
| `num_thread` | `4` | Ollama 使用的 CPU 執行緒數，`0` 代表由 Ollama 決定。不是越多越快。 |
| `keep_alive` | `30m` | 閒置多久後，Ollama 才把模型移出記憶體。 |

### `config/speak.json`

主動發言的時間設定，單位是秒。同樣在第一次載入 `ai.chat` 時建立。

| 欄位 | 預設值 | 說明 |
| --- | --- | --- |
| `topic_gap` | `300` | 安靜多久算話題結束。 |
| `min_messages` | `3` | 至少要有幾則訊息，bot 才會決定要不要加入話題。 |
| `join_delay` | `20` | 決定之前，先等聊天停下來多久。 |
| `reply_delay` | `8` | 加入話題後，等對方停下來多久才接話。 |
| `cooldown` | `600` | 說話之後，多久內不會主動加入別的話題。 |
| `remember` | `15` | 每個頻道在記憶體裡保留最近幾則訊息。 |
| `confirm_timeout` | `600` | 草稿多久沒有確認就取消。 |
| `echo_chance` | `0.5` | 只有一個人發「?」或表情時，跟著發的機率（0 到 1）。 |
| `echo_cooldown` | `60` | 跟著發之後，多久內不再跟。 |
| `echo_delay` | `2` | 跟風或接數字之前先等多久。 |

修改這兩個檔案後，執行 `/system extension reload ai.chat` 就會生效，不用重啟。

### 設定錯誤

欄位名稱、型別或內容寫錯時，bot 會告訴你錯在哪裡。`app.json` 或 `TOKEN.env` 有錯就無法啟動；
`ai.json` 或 `speak.json` 有錯，只有 `ai.chat` 不會載入。

## 執行

Windows：

```bat
run.bat
```

`run.bat` 使用 `%LOCALAPPDATA%\Programs\Python\Python313\python.exe`。Python 裝在別的位置時，請修改這個路徑。

任何系統：

```bash
python run.py
```

兩種方式都支援 `/system restart`。

## 指令

| 指令 | 誰可以用 | 說明 |
| --- | --- | --- |
| `/chat <message>` | 所有人 | 跟 bot 聊天。 |
| `/chat_reset` | 所有人 | 清除這裡的對話。開發者使用時，會連其他人的一起清除。 |
| `/speak master <開\|關>` | 開發者 | 所有頻道主動發言的總開關。預設開啟。 |
| `/speak channel <開\|關>` | 開發者 | 這個頻道的主動發言。預設關閉。 |
| `/speak confirm <開\|關>` | 開發者 | 送出前先確認。預設開啟。 |
| `/speak echo <開\|關>` | 開發者 | 跟風和數字接龍。預設開啟。 |
| `/speak status` | 開發者 | 查看開關和目前的話題。 |
| `/system restart` | 開發者 | 重新啟動 bot。 |
| `/system close` | 開發者 | 關閉 bot。 |
| `/system extension list` | 開發者 | 列出已載入的模組，每頁 10 個。 |
| `/system extension load <name>` | 開發者 | 載入模組。 |
| `/system extension unload <name>` | 開發者 | 卸載模組。`system.control` 本身不能卸載。 |
| `/system extension reload <name>` | 開發者 | 重新載入模組。 |

在伺服器裡，`/system` 和 `/speak` 預設只有管理員看得到。
輸入模組名稱時有自動完成。載入、卸載或重新載入模組後，如果指令沒有更新，請在 Discord 按 Ctrl + R。

## AI 聊天

```text
\明天看牙醫要帶什麼？
```

**什麼時候會回覆**

- 訊息以 `\` 開頭、使用 `/chat` 或傳私訊時，會回覆。
- 有人回覆 bot 的訊息時，會回覆；但如果回覆裡 @ 了別人就不會。
- 被 @ 到時，模型會先判斷是不是真的在跟 bot 說話，是才回覆。
- 其他時候都不出聲，除非頻道開啟了主動發言。

在伺服器用 `\` 聊天，或回覆 bot 時關掉通知，需要 `message_content` intent，`app.json` 和 Developer Portal 都要開啟。
`\*文字\*` 這種 Discord 跳脫寫法不會當成聊天。

**跟誰說話**

- `developer_ids` 裡的使用者是跟秘書說話。對話分開保存，其他人問不到。
- 其他人是跟社群成員說話，同一個頻道共用一份對話。有人認真問它是不是 AI 時，它會承認。

對話存在 `data/chat.json`。bot 一次只產生一則回覆，其他的要排隊。

### 主動發言

用 `/speak channel` 為每個頻道分別開啟。需要 `message_content` intent。

1. 新話題出現幾則訊息後，bot 會決定要不要加入，而且**只決定一次**。
2. 加入的話，會一直聊到大家道別，或超過 `topic_gap` 沒有人說話。
3. 不加入的話，整個話題都不出聲，除非有人找它說話。

不是對 bot 說的訊息只放在記憶體，不會寫進檔案或 log。跟 bot 的對話和它自己說的話會存檔。
`/speak` 的開關也會存檔，重啟後不用重新設定。

### 送出前確認

`/speak confirm` 預設開啟。草稿會先私訊給 `developer_ids` 的第一位使用者，用按鈕選擇送出、修改或不要送出。
主動發言，以及給開發者以外的人的回覆，都需要確認。

- 使用 AI 聊天前，請先把自己的 ID 填進 `developer_ids`。清單是空的就沒有人能確認，bot 只會回答缺了這個設定。
- 太晚同意就不會送出：主動發言在話題結束後失效，`/chat` 的回覆在 15 分鐘後失效。
- 成員私訊 bot 時，回覆同樣需要確認，所以負責確認的人看得到他們的問題。

### 跟風和數字接龍

在開啟主動發言的頻道，bot 還會做兩件不需要模型的事：

- **跟風**：有人只發了問號或一個表情時，跟著發一次。連續兩則以上就一定跟，只有一則時看機率。不參與的話題不會跟。
- **數字接龍**：看到 `1`、`2` 這樣連續的數字，就接下一個。

這些只會是問號、表情或數字，所以不用確認。不想要的話，用 `/speak echo` 關閉。

## 撰寫模組

在 `_src/models/<分類>/<模組>/` 建立一個套件，並在 `__init__.py` 寫一個 `setup` 函式。
模組的名稱是 `<分類>.<模組>`，例如 `system.control`。

```python
# _src/models/fun/ping/__init__.py
import discord
from discord import app_commands
from discord.ext import commands

from _src.core import Bot, developer_only
from _src.utils.logger import get_logger

log = get_logger("ping")


class Ping(commands.Cog):
    def __init__(self, bot: Bot) -> None:
        self.bot = bot
        self.store = bot.data.store("ping")  # data/ping.json

    @app_commands.command(description="Reply with pong")
    async def ping(self, interaction: discord.Interaction) -> None:
        record = await self.store.update(interaction.user.id, lambda r: r.update(count=r.get("count", 0) + 1))
        await interaction.response.send_message(f"Pong! ({record['count']})")

    @app_commands.command(description="Developers only")
    @developer_only()
    async def secret(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_message("Hi, developer.", ephemeral=True)


async def setup(bot: Bot) -> None:
    await bot.add_cog(Ping(bot))
```

模組可以使用這些功能：

- `bot.config`：已載入的 `AppConfig`。
- `bot.configs.json(name, Schema)`：把 `config/<name>.json` 讀成 dataclass，檔案不存在時會用預設值建立。
- `bot.data.store(name)`：存在 `data/<name>.json` 的 `Store`，提供 `get`、`all`、`set`、`update` 和 `delete`。
  取得的資料是複本，要用 `set()` 或 `update()` 才會儲存修改。
- `get_logger(name)`：名稱是 `bot.<name>` 的 logger，會寫到終端機和每日 log 檔。
- `developer_only()`：限制斜線指令只有 `developer_ids` 能用。
- `_src.utils.ai`：`AiClient` 介面和 `OllamaClient`，給需要語言模型的模組使用。
- 只支援斜線指令，不會處理文字指令。`on_message` 之類的 listener 仍然可以使用。
- 斜線指令拋出的錯誤由核心處理。

## 專案架構

```text
HishoChouSan/
├── _src/
│   ├── app/
│   │   ├── launcher.py          # 在子程序執行 bot，並負責重啟
│   │   └── main.py              # 讀取設定、設定 log、執行 bot
│   ├── core/
│   │   ├── bot.py               # Bot 類別：載入模組、同步指令、重啟
│   │   ├── checks.py            # developer_only() 檢查
│   │   ├── config.py            # AppConfig（app.json）和 TokenConfig（TOKEN.env）
│   │   ├── errors.py            # 斜線指令共用的錯誤處理
│   │   └── extensions.py        # 尋找 _src/models/ 底下的模組
│   ├── models/
│   │   ├── ai/
│   │   │   └── chat/            # AI 聊天、/chat 和 /speak 指令
│   │   └── system/
│   │       ├── control/         # /system 指令
│   │       └── event_log/       # 記錄 Discord 事件
│   └── utils/
│       ├── ai/                  # AI client 介面和 Ollama client
│       ├── config/              # 把 .env 和 .json 讀成 dataclass
│       ├── data/                # Store 介面和 JSON 儲存
│       └── logger/              # 終端機和每日 log 檔
├── docs/                        # 繁體中文 README 和更新日誌
├── config/                      # 第一次執行時產生（git 會忽略）
├── data/                        # 儲存的資料（git 會忽略）
├── logs/                        # 每日 log 檔（git 會忽略）
├── CHANGELOG.md
├── LICENSE
├── README.md
├── run.bat
└── run.py
```

## 授權

[MIT License](../LICENSE)。

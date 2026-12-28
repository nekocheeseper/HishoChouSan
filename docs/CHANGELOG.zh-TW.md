# 更新日誌

[English](../CHANGELOG.md) | 繁體中文

這裡記錄專案的所有更動。

---

## [Unreleased]

### 變更
- 回覆 bot 的訊息就算是在跟它說話，關掉通知也一樣；但如果回覆裡 @ 了別人就不算

### 修正
- 開啟確認但 `developer_ids` 是空的時候，bot 不再完全沒反應，會說明缺了什麼設定
- 有人回覆 bot 的訊息時，模型和負責確認的人現在看得到是在回哪一句
- 話題結束後才同意主動發言，不會再送出
- 被 @ 的回覆按了「不要」之後，bot 不會再加入話題
- `/chat` 等待確認超過 Discord 限制的 15 分鐘時，不會再發生錯誤
- bot 重啟或關閉後，確認訊息不會再留下按了沒反應的按鈕
- 讓 bot 停止的意外錯誤（例如啟動時沒有網路）現在會寫進 log 檔

---

## [0.6.0] - 2026-12-27

AI 聊天回來了，這次使用本機的 Ollama 模型。管理用的指令也全部搬到 `/system` 底下。

**從 0.5.0 升級時**

- 刪掉 `config/app.json` 的 `command_prefix`，否則 bot 無法啟動。
- 如果 `disabled_extensions` 裡有 `system.restart` 或 `system.extension_manager`，請換成 `system.control`。
- 使用 Python 3.13 以上；要用 AI 聊天，還要安裝 `ollama` 套件。

### 新增
- AI 聊天（`ai.chat`）：用 `\`、`/chat`、@ 或私訊跟 bot 說話，用 `/chat_reset` 重新開始
- 被 @ 到時，只有真的在跟 bot 說話才會回覆
- 兩種人設，對話分開保存：對開發者是秘書，對其他人是社群的一員
- 主動發言：bot 會自己加入話題，聊到結束為止，用 `/speak` 開關
- 跟風：跟著發「?」和單一表情，也會數字接龍，用 `/speak echo` 開關
- 回覆和主動發言送出前，可以先私訊給你確認
- `config/ai.json` 設定模型和人設，`config/speak.json` 調整主動發言的時間
- `bot.configs`，讓模組有自己的設定檔
- `docs/` 裡的繁體中文 README 和更新日誌

### 變更
- `/restart`、`/close` 和 `/extension` 改成 `/system restart`、`/system close` 和 `/system extension`
- `/system` 預設只有管理員看得到，`/system extension list` 也改成開發者專用
- 在任何系統都能重新啟動 bot，不再只限 `run.bat`

### 修正
- 斜線指令同步失敗時，bot 還是能啟動
- 只有同步失敗時，`/system extension` 的指令會清楚說明；設定檔寫錯時，`reload` 也會指出原因
- 儲存不是 dict 的資料會被擋下，不會再讓資料檔在重啟後讀不出來
- 遇到斷電，或 Windows 上有其他程式短暫占用檔案時，資料更不容易遺失
- `disabled_extensions` 寫了不存在的模組時會警告
- 其他套件的警告也會寫進 log 檔
- 不再記錄 discord.py 的 `DEBUG` log，因為裡面可能有訊息內容和 token

### 移除
- `command_prefix` 和文字指令，現在只使用斜線指令

---

## [0.5.0] - 2026-12-26

整個專案從頭重寫，不能沿用 0.4.0 的設定檔。

### 新增
- 自動載入 `_src/models/<分類>/<模組>/` 裡的模組，其中一個壞掉也不會影響其他模組
- 在 `app.json` 的 `disabled_extensions` 填入啟動時要略過的模組
- `/extension list`、`load`、`unload` 和 `reload` 斜線指令，支援自動完成和分頁清單
- `/restart` 和 `/close` 斜線指令；bot 以代碼 42 結束時，`run.bat` 會重新啟動它
- 用 `app.json` 的 `developer_ids` 設定開發者，並用 `developer_only()` 限制斜線指令
- 斜線指令共用的錯誤處理（冷卻中、權限不足、未預期的錯誤）
- `system.event_log` 模組，記錄訊息、反應、狀態變化和語音頻道移動
- 讀取 `config/app.json` 和 `config/TOKEN.env` 時會檢查型別
- 第一次執行時產生預設設定檔，而且不會覆蓋現有的檔案
- 資料儲存功能（`DataManager` 和 `Store`），存成 JSON，寫到一半中斷也不會弄壞原本的檔案
- 每日 log 檔（`logs/YYYY-MM-DD.log`）和彩色終端機輸出，包含 discord.py 的 log
- token 無效或沒有開啟 Privileged Intents 時，啟動時會顯示清楚的錯誤

### 變更
- 原始碼重新整理成 `_src/app`、`_src/core`、`_src/models` 和 `_src/utils`
- bot 的設定（指令前綴、log 等級、intents）移到 `config/app.json`
- `.gitignore` 現在會忽略整個 `config/`、`data/` 和 `logs/` 資料夾
- 依照新的架構重寫 README

### 移除
- AI 聊天模組和 Ollama 整合
- achievements、data、last_logg 和 trush_can（釣魚、轉蛋、拉霸機）模組
- `join` 和 `leave` 語音文字指令
- `run.sh`、`requirements.txt`、`mod_requirements.txt`、`pyproject.toml`、`TODO.md` 和 `test/`

---

## [0.4.0] - 2026-08-26

### 新增
- 新增設定系統

### 變更
- 改善文字格式
- 放棄使用 ruff

### Eated
- Eated some apple

---

## [0.3.0] - 2026-08-20

### 新增
- 新增一些垃圾 XD

### 變更
- 改善文字格式

### 修正
- 無

---

## [0.2.1] - 2026-07-04

### 新增
- 補上更多程式碼註解

### 變更
- 一些小更動

### 修正
- 無

---

## [0.2.0] - 2026-07-01

### 新增
- AI 核心和 AI 聊天模組（beta）
- test/、config/ 和 ai_group_chat/ 的預留位置
- TODO.md
- 這份更新日誌

### 變更
- 調整 Discord intents 設定
- 整理 import

### 修正
- 修正 Cog 載入問題
- 修正事件分派器的警告

---

## [0.1.0] - 2026-06-26

### 新增
- 初始專案架構
- 模組載入系統
- 基本的事件分派器
- Logger 系統
- 執行腳本（bat/sh）

### 變更
- 無

### 修正
- 無

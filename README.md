# HishoChouSan

English | [繁體中文](docs/README.zh-TW.md)

A modular Discord bot built on [discord.py](https://github.com/Rapptz/discord.py).
The core handles configuration, logging, data storage, extension loading and errors,
so each feature can live in its own extension.

## Status

Early development. The project was rebuilt from scratch in version 0.5.0, and AI chat came back in 0.6.0.
See [CHANGELOG.md](CHANGELOG.md) for details.

## Features

- **AI chat**: talk to a local [Ollama](https://ollama.com/) model with `\`, `/chat`, a mention or a direct message.
  The bot is a secretary to its developers and a community member to everyone else.
- **Proactive chat**: in channels you choose, the bot can join a topic and stay until it ends.
  You can approve each message before it is sent.
- **Automatic extension loading**: extensions under `_src/models/` are found and loaded at startup.
  If one is broken, the others still work.
- **Management from Discord**: load, unload and reload extensions, or restart and shut down the bot, with `/system`.
- **Checked configuration**: config files are created with default values on the first run and checked every time they are read.
  Existing files are never overwritten.
- **Data storage**: a simple `Store` interface that saves to JSON files. An interrupted write doesn't damage existing data.
- **Logging**: colored console output, plus one file per day in `logs/`. This includes logs from discord.py
  and warnings from other libraries.
- **Shared error handling**: the core answers and logs slash command errors, so extensions don't have to.
- **Event log**: records who sent a message (not its content), reactions, status changes and voice channel moves.

## Requirements

- Python 3.13 or newer (`run.bat` points to Python 3.13)
- [discord.py](https://pypi.org/project/discord.py/)
- [python-dotenv](https://pypi.org/project/python-dotenv/)
- [ollama](https://pypi.org/project/ollama/) (Python package), plus a running [Ollama](https://ollama.com/) with a downloaded model, for AI chat.
  If you don't need it, add `"ai.chat"` to `disabled_extensions`.

## Installation

```bash
git clone https://github.com/nekocheeseper/HishoChouSan.git
cd HishoChouSan
pip install discord.py python-dotenv ollama
```

For AI chat, also download the default model, or set another one in `config/ai.json`:

```bash
ollama pull ministral-3:8b-instruct-2512-q4_K_M
```

## Configuration

Run the bot once. It creates `config/app.json` and `config/TOKEN.env`, then stops and asks for the token.

### `config/TOKEN.env`

Put your bot token from the [Discord Developer Portal](https://discord.com/developers/applications) here:

```env
TOKEN='your-bot-token'
```

### `config/app.json`

Generated with these defaults:

```json
{
    "logger_level": "INFO",
    "developer_ids": [],
    "intents": ["guilds", "messages", "reactions", "voice_states"],
    "disabled_extensions": [],
    "sync_on_start": true
}
```

| Key | Description |
| --- | --- |
| `logger_level` | Log level: `DEBUG`, `INFO`, `WARNING`, `ERROR` or `CRITICAL`. discord.py's own logs never go below `INFO`. |
| `developer_ids` | Discord user IDs allowed to use developer-only commands. The first one also approves AI chat replies. |
| `intents` | Gateway intents to enable, named as the attributes of `discord.Intents`. |
| `disabled_extensions` | Extensions to skip at startup, e.g. `"system.event_log"`. |
| `sync_on_start` | Whether to sync slash commands with Discord on startup. |

Privileged intents such as `presences`, `members` and `message_content` must also be turned on in the
Developer Portal, or the bot refuses to start. For example, the event log only records status changes
when both `presences` and `members` are enabled.

### `config/ai.json`

Created the first time the `ai.chat` extension loads.

| Key | Default | Description |
| --- | --- | --- |
| `host` | `http://127.0.0.1:11434` | Address of the Ollama server. |
| `model` | `ministral-3:8b-instruct-2512-q4_K_M` | Ollama model name, as shown by `ollama list`. |
| `prefix` | `\` | Text that starts a chat message in servers. Not needed in direct messages. |
| `secretary_persona` | (in Chinese) | Who the bot is when talking to users in `developer_ids`. |
| `member_persona` | (in Chinese) | Who the bot is when talking to everyone else. |
| `history_limit` | `20` | Messages kept per conversation. When exceeded, the older half is dropped. |
| `context_tokens` | `4096` | How much text the model can read at once. Larger is slower and uses more memory. |
| `max_reply_tokens` | `512` | Maximum length of one reply. |
| `temperature` | `0.7` | Higher is more varied, lower is more predictable. |
| `num_thread` | `4` | CPU threads Ollama uses; `0` lets Ollama decide. More is not always faster. |
| `keep_alive` | `30m` | How long Ollama keeps an idle model in memory. |

### `config/speak.json`

Timing of proactive chat, in seconds. Also created when `ai.chat` first loads.

| Key | Default | Description |
| --- | --- | --- |
| `topic_gap` | `300` | Silence that ends a topic. |
| `min_messages` | `3` | Messages needed before the bot decides whether to join a topic. |
| `join_delay` | `20` | Pause in the chat before making that decision. |
| `reply_delay` | `8` | Pause before continuing a topic it has joined. |
| `cooldown` | `600` | After speaking, how long it won't join another topic by itself. |
| `remember` | `15` | Recent messages kept in memory per channel. |
| `confirm_timeout` | `600` | How long a draft waits for approval before it is dropped. |
| `echo_chance` | `0.5` | Chance (0 to 1) of repeating a `?` or emoji that only one person sent. |
| `echo_cooldown` | `60` | After repeating one, how long before repeating again. |
| `echo_delay` | `2` | Pause before echoing or counting. |

After editing either file, run `/system extension reload ai.chat`; no restart is needed.

### Config errors

If a key, type or value is wrong, the bot tells you which one. A mistake in `app.json` or `TOKEN.env`
stops the bot from starting; a mistake in `ai.json` or `speak.json` only keeps `ai.chat` from loading.

## Running

On Windows:

```bat
run.bat
```

`run.bat` uses `%LOCALAPPDATA%\Programs\Python\Python313\python.exe`. Edit that path if Python is installed elsewhere.

On any system:

```bash
python run.py
```

`/system restart` works either way.

## Commands

| Command | Who can use it | Description |
| --- | --- | --- |
| `/chat <message>` | Everyone | Talk to the bot. |
| `/chat_reset` | Everyone | Forget the conversation here. Developers also clear everyone else's. |
| `/speak master <開\|關>` | Developers | Master switch for proactive chat in all channels. On by default. |
| `/speak channel <開\|關>` | Developers | Proactive chat in this channel. Off by default. |
| `/speak confirm <開\|關>` | Developers | Ask for approval before sending. On by default. |
| `/speak echo <開\|關>` | Developers | Echoing and number counting. On by default. |
| `/speak status` | Developers | Show the switches and the current topic. |
| `/system restart` | Developers | Restart the bot. |
| `/system close` | Developers | Shut the bot down. |
| `/system extension list` | Developers | Show loaded extensions, 10 per page. |
| `/system extension load <name>` | Developers | Load an extension. |
| `/system extension unload <name>` | Developers | Unload an extension. `system.control` itself can't be unloaded. |
| `/system extension reload <name>` | Developers | Reload an extension. |

In servers, `/system` and `/speak` are only shown to administrators by default.
Extension names autocomplete. If the commands don't update after loading, unloading or reloading an extension,
press Ctrl + R in Discord.

## AI chat

```text
\What should I bring to the dentist tomorrow?
```

**When the bot replies**

- When a message starts with `\`, uses `/chat` or is a direct message.
- When someone replies to one of its messages, unless the reply mentions someone else.
- When mentioned, only if the model decides that the message is really meant for the bot.
- Otherwise it stays quiet, except in channels where proactive chat is on.

In servers, `\` and replies with the ping turned off need the `message_content` intent, both in `app.json` and in the Developer Portal.
Discord escapes such as `\*text\*` are not treated as chat.

**Who it is talking to**

- Users in `developer_ids` talk to the secretary. Their conversations are kept separate, so others can't ask about them.
- Everyone else talks to the community member, and shares one conversation per channel.
  It admits to being an AI when sincerely asked.

Conversations are saved in `data/chat.json`. Replies are generated one at a time, so others wait in line.

### Proactive chat

Turn it on per channel with `/speak channel`. It needs the `message_content` intent.

1. After a few messages in a new topic, the bot decides **once** whether to join.
2. If it joins, it keeps taking part until people say goodbye or nobody talks for `topic_gap`.
3. If it doesn't, it stays quiet for the whole topic, unless someone talks to it.

Messages that aren't addressed to the bot are kept in memory only, never in files or logs. Conversations with the bot
and what it says itself are saved.
The `/speak` switches are saved too, so they survive a restart.

### Approval before sending

`/speak confirm` is on by default. Drafts go by direct message to the first user in `developer_ids`,
with buttons to send, edit or drop them. This covers proactive messages and replies to anyone but the developers.

- Add your own ID to `developer_ids` before using AI chat. If the list is empty, nobody can approve,
  so the bot only answers that this setting is missing.
- Approving too late sends nothing: a proactive message expires when its topic ends, and a `/chat` reply after 15 minutes.
- Replies to members' direct messages need approval too, so the approver can read those questions.

### Echoing and counting

In channels with proactive chat on, the bot also joins in without using the model:

- **Echoing**: repeats a message that is only question marks or a single emoji. It always does so when two or more
  are sent in a row, and otherwise by chance. It doesn't echo in topics it stays out of.
- **Counting**: after two consecutive numbers such as `1`, `2`, it sends the next one.

These need no approval, since they can only be question marks, emoji or numbers. Turn them off with `/speak echo`.

## Writing an extension

An extension is a package at `_src/models/<category>/<name>/` with a `setup` function in its `__init__.py`.
Its name is `<category>.<name>`, for example `system.control`.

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

What an extension can use:

- `bot.config`: the loaded `AppConfig`.
- `bot.configs.json(name, Schema)`: reads `config/<name>.json` into a dataclass, creating it with defaults if missing.
- `bot.data.store(name)`: a `Store` saved at `data/<name>.json`, with `get`, `all`, `set`, `update` and `delete`.
  Records are copies, so changes are saved only through `set()` or `update()`.
- `get_logger(name)`: a logger named `bot.<name>` that writes to the console and the daily log file.
- `developer_only()`: a check that limits a slash command to `developer_ids`.
- `_src.utils.ai`: the `AiClient` interface and `OllamaClient`, for extensions that need a language model.
- Only slash commands are supported; text commands are not processed. Listeners such as `on_message` still work.
- Errors raised in slash commands are handled by the core.

## Project structure

```text
HishoChouSan/
├── _src/
│   ├── app/
│   │   ├── launcher.py          # Runs the bot in a child process and restarts it
│   │   └── main.py              # Loads config, sets up logging, runs the bot
│   ├── core/
│   │   ├── bot.py               # Bot class: loads extensions, syncs commands, restart
│   │   ├── checks.py            # developer_only() check
│   │   ├── config.py            # AppConfig (app.json) and TokenConfig (TOKEN.env)
│   │   ├── errors.py            # Shared slash command error handler
│   │   └── extensions.py        # Finds extensions under _src/models/
│   ├── models/
│   │   ├── ai/
│   │   │   └── chat/            # AI chat, /chat and /speak commands
│   │   └── system/
│   │       ├── control/         # /system commands
│   │       └── event_log/       # Logs Discord events
│   └── utils/
│       ├── ai/                  # AI client interface and Ollama client
│       ├── config/              # Reads .env and .json files into dataclasses
│       ├── data/                # Store interface and JSON storage
│       └── logger/              # Console and daily file logging
├── docs/                        # Traditional Chinese README and changelog
├── config/                      # Generated on first run (git-ignored)
├── data/                        # Stored data (git-ignored)
├── logs/                        # Daily log files (git-ignored)
├── CHANGELOG.md
├── LICENSE
├── README.md
├── run.bat
└── run.py
```

## License

[MIT License](LICENSE).

# HishoChouSan

A modular Discord bot framework built on [discord.py](https://github.com/Rapptz/discord.py).
The core takes care of configuration, logging, data storage, extension loading and error handling,
so each feature can live in its own self-contained extension.

## Status

Early development. The project was rebuilt from scratch in version 0.5.0; see [CHANGELOG.md](CHANGELOG.md).

## Features

- **Automatic extension loading**: every package under `_src/models/<category>/<name>/` is found and loaded at startup.
  A broken extension is logged and skipped without stopping the others.
- **Extension management from Discord**: list, load, unload and reload extensions with slash commands, no restart needed.
- **Restart and shutdown commands**: `/system restart` and `/system close`, limited to the developers listed in the config.
- **Typed configuration**: `config/app.json` and `config/TOKEN.env` are read into dataclasses and type-checked.
  Missing files are generated with default values on the first run, and existing files are never overwritten.
- **Data storage**: a small key/record `Store` interface, currently backed by one JSON file per store with safe (atomic) writes.
- **Logging**: colored console output plus one log file per day in `logs/`. discord.py's own logs go to the same place.
- **Shared error handling**: slash command errors (cooldowns, missing permission, unexpected exceptions) are answered
  and logged in one place, so extensions don't need their own handlers.
- **AI chat**: talk to a local [Ollama](https://ollama.com/) model with `\`, `/chat`, a mention or a direct message.
  The bot is a secretary to its developers and a regular community member to everyone else.
- **Proactive chat**: in channels you enable, the bot can join a topic, follow it until it ends and then leave.
  Drafts can be sent to you for approval first.
- **Event log extension**: writes messages, reactions, status changes and voice channel moves to the log.

## Requirements

- Python 3.13 (the code uses Python 3.12+ syntax, and `run.bat` points to Python 3.13)
- [discord.py](https://pypi.org/project/discord.py/)
- [python-dotenv](https://pypi.org/project/python-dotenv/)
- [ollama](https://pypi.org/project/ollama/) (Python package), plus a running Ollama with a downloaded model, for AI chat

## Installation

```bash
git clone https://github.com/nekocheeseper/HishoChouSan.git
cd HishoChouSan
pip install discord.py python-dotenv ollama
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
| `developer_ids` | Discord user IDs allowed to use developer-only commands. |
| `intents` | Gateway intents to enable, named as the attributes of `discord.Intents`. |
| `disabled_extensions` | Extensions to skip at startup, e.g. `"system.event_log"`. |
| `sync_on_start` | Whether to sync slash commands with Discord on startup. |

Privileged intents such as `presences`, `members` and `message_content` must also be turned on in the
Developer Portal, or the bot refuses to start. For example, the event log only records status changes
when both `presences` and `members` are enabled.

### `config/ai.json`

Created the first time the `ai.chat` extension loads.

| Key | Description |
| --- | --- |
| `host` | Address of the Ollama server. |
| `model` | Ollama model name, as shown by `ollama list`. |
| `prefix` | Text that starts a chat message in servers. Not needed in direct messages. |
| `secretary_persona` | Who the bot is when talking to users in `developer_ids`. |
| `member_persona` | Who the bot is when talking to everyone else. |
| `history_limit` | Messages kept per conversation. When exceeded, the older half is dropped. |
| `context_tokens` | How much text the model can read at once. Larger is slower and uses more memory. |
| `max_reply_tokens` | Maximum length of one reply. |
| `temperature` | Higher is more varied, lower is more predictable. |
| `num_thread` | CPU threads Ollama uses; `0` lets Ollama decide. More is not always faster. |
| `keep_alive` | How long Ollama keeps an idle model in memory. |

### `config/speak.json`

Timing of proactive chat, in seconds. Also created when `ai.chat` first loads.

| Key | Description |
| --- | --- |
| `topic_gap` | Silence that ends a topic. |
| `min_messages` | Messages needed before the bot decides whether to join a topic. |
| `join_delay` | Pause in the chat before making that decision. |
| `reply_delay` | Pause before continuing a topic it has joined. |
| `cooldown` | After speaking, how long it won't join another topic by itself. |
| `remember` | Recent messages kept in memory per channel. |
| `confirm_timeout` | How long a draft waits for approval before it is dropped. |
| `echo_chance` | Chance (0 to 1) of repeating a `?` or emoji that only one person sent. |
| `echo_cooldown` | After repeating one, how long before repeating again. |
| `echo_delay` | Pause before echoing or counting. |

After editing either file, run `/system extension reload ai.chat`; no restart is needed.

Unknown keys, wrong types and unknown intents or log levels are reported with a clear error at startup.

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

Both ways run the bot in a child process and start it again after `/system restart`.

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

In servers, `/system` is only shown to administrators by default.
Extension names autocomplete. After loading or unloading, the command tree is synced again;
press Ctrl + R in Discord if the commands don't update.

## AI chat

```text
\What should I bring to the dentist tomorrow?
```

- Starting a message with `\`, using `/chat`, or sending a direct message always gets a reply.
  In servers, `\` needs the `message_content` intent, both in `app.json` and in the Developer Portal.
- When mentioned, the bot first asks the model whether the message is really addressed to it, and stays silent if not.
- Other messages are ignored, except in channels where proactive chat is on.
- Users in `developer_ids` talk to the secretary, in a conversation of their own that others can't reach by asking.
  Everyone else talks to the community member persona. It admits to being an AI when sincerely asked.
- Discord escapes such as `\*text\*` are not treated as chat.
- Other users share one conversation per channel. All conversations are stored in `data/chat.json`.
- Replies are generated one at a time; others wait in line.

### Proactive chat

Turn it on per channel with `/speak channel`. It needs the `message_content` intent.

1. After a few messages in a new topic, the bot decides **once** whether to join.
2. If it joins, it keeps taking part until the topic ends: people say goodbye, or nobody talks for `topic_gap`.
3. If it doesn't, it stays silent for the whole topic, unless someone talks to it.

While `/speak confirm` is on, both proactive messages and replies to anyone but the developers are first sent by
direct message to the first user in `developer_ids`, with buttons to send, edit or drop them.
This includes replies in members' direct messages, so that user can read those questions.

The bot also follows along without using the model, in the same channels:

- **Echoing**: repeats a message that is only question marks or a single emoji. Always when two or more people sent it
  in a row, otherwise by chance. Not in topics it stays out of.
- **Counting**: after two consecutive numbers such as `1`, `2`, it sends the next one.

These are sent without approval, since they can only be question marks, emoji or numbers. Use `/speak echo` to turn them off.

In enabled channels, recent messages are kept in memory only, never in files or logs. What the bot itself says is saved.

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

What the core gives an extension:

- `bot.config`: the loaded `AppConfig`.
- `bot.configs.json(name, Schema)`: reads `config/<name>.json` into a dataclass, creating it with defaults if missing.
- `bot.data.store(name)`: a `Store` saved at `data/<name>.json`, with `get`, `all`, `set`, `update` and `delete`.
  Records are copies, so changes are saved only through `set()` or `update()`.
- `get_logger(name)`: a logger named `bot.<name>` that writes to the console and the daily log file.
- `developer_only()`: a check that limits a slash command to `developer_ids`.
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
│   │   │   └── chat/            # AI chat and /chat commands
│   │   └── system/
│   │       ├── control/         # /system commands
│   │       └── event_log/       # Logs Discord events
│   └── utils/
│       ├── ai/                  # AI client interface and Ollama client
│       ├── config/              # Reads .env and .json files into dataclasses
│       ├── data/                # Store interface and JSON storage
│       └── logger/              # Console and daily file logging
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

# Changelog 

English | [繁體中文](docs/CHANGELOG.zh-TW.md)

All changes to this project will be documented in this file.

---

## [Unreleased]

### Changed
- Replying to one of the bot's messages now counts as talking to it, even with the ping turned off, unless the reply mentions someone else

### Fixed
- The bot no longer stays silent when approval is on and `developer_ids` is empty; it says what is missing
- When someone replies to one of the bot's messages, the model and the approver now see which message it was
- Approving a proactive message after its topic has ended no longer sends it
- Rejecting a reply to a mention no longer makes the bot join the topic
- `/chat` no longer ends in an error when approval takes longer than the 15 minutes Discord allows
- Approval messages no longer keep dead buttons after the bot restarts or shuts down
- Unexpected errors that stop the bot, such as having no network at startup, are now written to the log file

---

## [0.6.0] - 2026-12-27

AI chat is back, now running on a local Ollama model, and all management commands live under `/system`.

**When upgrading from 0.5.0**

- Delete `command_prefix` from `config/app.json`, or the bot will not start.
- If `disabled_extensions` lists `system.restart` or `system.extension_manager`, replace it with `system.control`.
- Use Python 3.13 or newer, and install the `ollama` package for AI chat.

### Added
- AI chat (`ai.chat`): talk to the bot with `\`, `/chat`, a mention or a direct message, and start over with `/chat_reset`
- When mentioned, the bot replies only if the message is really meant for it
- Two personas with separate conversations: a secretary for developers, a community member for everyone else
- Proactive chat: the bot can join a topic by itself and stay until it ends. Switch it with `/speak`
- Echoing of `?` and single emoji, and number counting. Switch them with `/speak echo`
- Approval by direct message before the bot's replies and proactive messages are sent
- `config/ai.json` for the model and personas, `config/speak.json` for the timing of proactive chat
- `bot.configs`, so extensions can have their own config files
- Traditional Chinese README and changelog in `docs/`

### Changed
- `/restart`, `/close` and `/extension` moved to `/system restart`, `/system close` and `/system extension`
- `/system` is shown only to administrators by default, and `/system extension list` is now for developers only
- Restarting works on any system, not only with `run.bat`

### Fixed
- The bot still starts when syncing slash commands fails
- `/system extension` commands now say so when only the sync failed, and `reload` explains what is wrong in a config file
- Saving a record that is not a dict is rejected, instead of making the data file unreadable after a restart
- Data files are safer against power cuts, and against other programs briefly locking them on Windows
- Unknown names in `disabled_extensions` now give a warning
- Warnings from other libraries are now written to the log files
- discord.py's `DEBUG` logs are no longer recorded, since they can contain messages and tokens

### Removed
- `command_prefix` and text commands; the bot now uses slash commands only

---

## [0.5.0] - 2026-12-26

Rebuilt the project from scratch. Configuration files from 0.4.0 are not compatible.

### Added
- Automatic extension loading from `_src/models/<category>/<name>/`; a failing extension no longer stops the others
- `disabled_extensions` in `app.json` to skip extensions at startup
- `/extension list`, `load`, `unload` and `reload` slash commands, with autocomplete and a paged list
- `/restart` and `/close` slash commands; `run.bat` restarts the bot when it exits with code 42
- `developer_ids` in `app.json` and a `developer_only()` check for slash commands
- Shared error handler for slash commands (cooldown, missing permission, unexpected errors)
- `system.event_log` extension for messages, reactions, status changes and voice channel moves
- Typed configuration: `config/app.json` and `config/TOKEN.env` are checked against dataclasses
- Default config files are generated on the first run and never overwritten
- Data storage layer (`DataManager` and `Store`) with a JSON backend and atomic writes
- Daily log files (`logs/YYYY-MM-DD.log`) and colored console output, including discord.py's logs
- Clear startup errors for an invalid token or missing privileged intents

### Changed
- Source reorganized into `_src/app`, `_src/core`, `_src/models` and `_src/utils`
- Bot settings (command prefix, log level, intents) moved to `config/app.json`
- `.gitignore` now ignores the whole `config/`, `data/` and `logs/` folders
- README rewritten for the new structure

### Removed
- AI chat module and Ollama integration
- Achievements, data, last_logg and trush_can (fishing, gacha, slot machine) modules
- `join` and `leave` voice text commands
- `run.sh`, `requirements.txt`, `mod_requirements.txt`, `pyproject.toml`, `TODO.md` and `test/`

---

## [0.4.0] - 2026-08-26

### Added
- Added configuration system

### Changed
- Improved text formatting
- Abandon ruff

### Eated
- Eated some apple

---

## [0.3.0] - 2026-08-20

### Added
- Added some trush XD

### Changed
- Improved text formatting

### Fixed
- None

---

## [0.2.1] - 2026-07-04

### Added
- Additional code comments

### Changed
- Some minor changes

### Fixed
- None

---

## [0.2.0] - 2026-07-01

### Added
- AI core and AI chat modules (beta)
- test/, config/, and ai_group_chat/ placeholders
- TODO.md
- This changelog

### Changed
- Refined Discord intents configuration
- Cleaned up imports

### Fixed
- Fixed Cog loading issue
- Fixed event dispatcher warning

---

## [0.1.0] - 2026-06-26

### Added
- Initial project structure
- Module loading system
- Basic event dispatcher
- Logger system
- Run scripts (bat/sh)

### Changed
- None

### Fixed
- None

# Changelog 

All changes to this project will be documented in this file.

---

## [Unreleased]

### Added
- `ai.chat` extension: chat with a local Ollama model using `\`, `/chat`, mentions or direct messages, with `/chat_reset`
- Mentions are answered only when the message is addressed to the bot
- Separate personas and conversations for developers (secretary) and everyone else (community member)
- Proactive chat that follows topics: joins or skips each topic as a whole, with `/speak` switches and `config/speak.json`
- Echoing of `?` and single emoji, and number counting, with `/speak echo`
- Optional approval by direct message before replies and proactive messages are sent
- `config/ai.json` for the model, personas and chat settings
- `bot.configs` so extensions can load their own config files

### Fixed
- `/system extension reload` now explains the cause when a config file is invalid

### Removed
- `command_prefix` in `app.json`; delete the line from existing files, or the bot will not start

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

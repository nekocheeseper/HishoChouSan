import datetime
import logging
import pathlib
from collections.abc import Callable


class ColourFormatter(logging.Formatter):
    """
    Console log formatter based on the Discord.py implementation.

    Modified to keep only the colored console output.

    """

    COLOURS: list[tuple[int, str]] = [
        (logging.DEBUG, "\x1b[40;1m"),
        (logging.INFO, "\x1b[34;1m"),
        (logging.WARNING, "\x1b[33;1m"),
        (logging.ERROR, "\x1b[31m"),
        (logging.CRITICAL, "\x1b[41m"),
    ]

    FORMATS: dict[int, logging.Formatter] = {
        level: logging.Formatter(
            f"\x1b[30;1m%(asctime)s\x1b[0m {colour}%(levelname)-8s\x1b[0m \x1b[35m%(name)s\x1b[0m %(message)s",
            "%Y-%m-%d %H:%M:%S",
        )
        for level, colour in COLOURS
    }

    def format(self, record: logging.LogRecord) -> str:
        formatter: logging.Formatter | None = self.FORMATS.get(record.levelno)
        if formatter is None:
            formatter = self.FORMATS[logging.DEBUG]
        if record.exc_info:
            text: str = formatter.formatException(record.exc_info)
            record.exc_text = f"\x1b[31m{text}\x1b[0m"
        output: str = formatter.format(record)
        record.exc_text = None
        return output


class DailyFileHandler(logging.FileHandler):
    """Log handler that creates a new log file each day."""

    def __init__(self, log_dir: str | pathlib.Path) -> None:
        self.log_dir: pathlib.Path = pathlib.Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.current_date: datetime.date = datetime.date.today()
        filename: pathlib.Path = self.log_dir / f"{self.current_date}.log"
        super().__init__(filename, mode="a", encoding="utf-8")

    def reopen_if_needed(self) -> None:
        today: datetime.date = datetime.date.today()
        if today == self.current_date:
            return
        if self.stream is not None:
            self.stream.close()
            self.stream = None
        self.current_date = today
        self.baseFilename = str(self.log_dir / f"{today}.log")
        self.stream = self._open()

    def emit(self, record: logging.LogRecord) -> None:
        try:
            self.reopen_if_needed()
            super().emit(record)
        except Exception:
            self.handleError(record)


class _Logger_Instance:
    def __init__(self, log_header: str, log_name: str, level: int | str, log_file_handler: logging.FileHandler,) -> None:
        handler: logging.Handler = logging.StreamHandler()
        handler.setFormatter(ColourFormatter())
        self.logger: logging.Logger = logging.getLogger(f"{log_header}.{log_name}")
        self.logger.setLevel(level)
        self.logger.addHandler(handler)
        self.logger.addHandler(log_file_handler)

    def debug(self, context: str) -> None:
        self.logger.debug(context)

    def info(self, context: str) -> None:
        self.logger.info(context)

    def warning(self, context: str) -> None:
        self.logger.warning(context)

    def error(self, context: str) -> None:
        self.logger.error(context)

    def critical(self, context: str) -> None:
        self.logger.critical(context)

class Bad_Logger_Instance():
    def callback(self, context: str) -> None:
        return 
    def __getattr__(self, name: str) -> Callable[[str], None]:
        return self.callback


class _Logger:
    def __init__(self) -> None:
        self._Logger_Instance: type[_Logger_Instance] = _Logger_Instance
        self.Bad_Logger_Instance: type[Bad_Logger_Instance] = Bad_Logger_Instance
        self.log_header: str
        self.level: int | str
        self.daily_file_handler: DailyFileHandler
        self.inited = False

    def __getattr__(self, name: str) -> _Logger_Instance | Bad_Logger_Instance:
        instance: _Logger_Instance | Bad_Logger_Instance
        if not self.inited:
            print(f"Logger has not been initialized, log_name: {name}")
            instance = self.Bad_Logger_Instance()
            object.__setattr__(self, name, instance)
            return instance
        instance = self._Logger_Instance(self.log_header, name, self.level, self.daily_file_handler)
        object.__setattr__(self, name, instance)
        return instance

    def init(self, log_dir: str | pathlib.Path = "", log_header: str = "logger", level: int | str = logging.INFO) -> None:
        if self.inited:
            raise RuntimeError("Logger has already been initialized.")
        self._Logger_Instance = _Logger_Instance
        self.log_header = log_header
        if isinstance(level, str): level = level.upper()
        self.level = level
        log_dir = pathlib.Path(log_dir) / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        self.daily_file_handler = DailyFileHandler(log_dir=str(log_dir))
        self.daily_file_handler.setFormatter(
            logging.Formatter(
                "%(asctime)s %(levelname)-8s %(name)s %(message)s",
                "%Y-%m-%d %H:%M:%S"
            )
        )
        discord_logger: logging.Logger = logging.getLogger("discord")
        
        discord_logger.setLevel(self.level)
        discord_logger.addHandler(self.daily_file_handler)
        self.inited = True

    def set_level(self, level: int = logging.INFO) -> None:
        if not self.inited:
            raise RuntimeError("Logger has not been initialized.")
        self.level = level
        for logger in logging.Logger.manager.loggerDict.values():
            if isinstance(logger, logging.Logger):
                logger.setLevel(level)


Logger: _Logger = _Logger()
Logger_Template: type[_Logger] = _Logger

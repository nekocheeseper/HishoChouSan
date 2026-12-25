import logging

DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"


class PlainFormatter(logging.Formatter):
    """寫入檔案用,沒有顏色。"""

    def __init__(self) -> None:
        super().__init__("%(asctime)s %(levelname)-8s %(name)s %(message)s", DATE_FORMAT)


class ColourFormatter(logging.Formatter):
    """終端機用,修改自 discord.py 的實作。"""

    COLOURS: dict[int, str] = {
        logging.DEBUG: "\x1b[40;1m",
        logging.INFO: "\x1b[34;1m",
        logging.WARNING: "\x1b[33;1m",
        logging.ERROR: "\x1b[31m",
        logging.CRITICAL: "\x1b[41m",
    }

    FORMATS: dict[int, logging.Formatter] = {
        level: logging.Formatter(
            f"\x1b[30;1m%(asctime)s\x1b[0m {colour}%(levelname)-8s\x1b[0m \x1b[35m%(name)s\x1b[0m %(message)s",
            DATE_FORMAT,
        )
        for level, colour in COLOURS.items()
    }

    def format(self, record: logging.LogRecord) -> str:
        formatter = self.FORMATS.get(record.levelno, self.FORMATS[logging.DEBUG])
        if record.exc_info:
            record.exc_text = f"\x1b[31m{formatter.formatException(record.exc_info)}\x1b[0m"
        output: str = formatter.format(record)
        # 清掉快取,避免顏色碼被寫進檔案
        record.exc_text = None
        return output

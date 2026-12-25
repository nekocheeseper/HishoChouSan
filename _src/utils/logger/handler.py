import datetime
import logging
import pathlib
from io import TextIOWrapper


class DailyFileHandler(logging.FileHandler):
    """每天寫入一個新的檔案:<log_dir>/YYYY-MM-DD.log"""

    def __init__(self, log_dir: str | pathlib.Path) -> None:
        self.log_dir: pathlib.Path = pathlib.Path(log_dir).resolve()
        self.current_date: datetime.date = datetime.date.today()
        super().__init__(self._path(), mode="a", encoding="utf-8")

    def _path(self) -> pathlib.Path:
        return self.log_dir / f"{self.current_date}.log"

    def _open(self) -> TextIOWrapper:
        # 每次開檔都確認資料夾存在,執行中被刪除也能重建
        self.log_dir.mkdir(parents=True, exist_ok=True)
        return super()._open()

    def emit(self, record: logging.LogRecord) -> None:
        try:
            self._rotate_if_needed()
            super().emit(record)
        except Exception:
            # log 寫入失敗不應該中斷正在執行的指令
            self.handleError(record)

    def _rotate_if_needed(self) -> None:
        today = datetime.date.today()
        if today == self.current_date:
            return
        if self.stream is not None:
            self.stream.close()
            self.stream = None
        self.current_date = today
        self.baseFilename = str(self._path())
        self.stream = self._open()

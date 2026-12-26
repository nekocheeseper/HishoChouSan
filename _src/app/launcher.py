import pathlib
import signal
import subprocess
import sys

# bot 以這個 exit code 結束時會重新啟動
RESTART_CODE: int = 42
# run.py 收到這個參數時直接執行 bot,而不是 launcher
BOT_FLAG: str = "--bot"


def launch(script: pathlib.Path) -> int:
    """在子程序執行 bot,需要重啟時再開一個新的,確保所有程式碼都重新載入。"""
    # Ctrl + C 會同時送到子程序,由 bot 自己關閉,launcher 只要等它結束
    signal.signal(signal.SIGINT, lambda *_: None)
    while True:
        code = subprocess.call([sys.executable, str(script), BOT_FLAG], cwd=script.parent)
        if code != RESTART_CODE:
            return code

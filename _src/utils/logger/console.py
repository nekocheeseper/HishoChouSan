import sys
from typing import TextIO


def supports_colour(stream: TextIO) -> bool:
    """輸出到終端機,而且終端機看得懂顏色碼時才回傳 True。"""
    if not stream.isatty():
        return False
    if sys.platform != "win32":
        return True

    # Windows 要先開啟 VT 模式,開啟失敗代表是不支援顏色的舊版終端機
    import ctypes
    import msvcrt

    enable_vt = 0x0004
    kernel32 = ctypes.WinDLL("kernel32")
    handle = ctypes.c_void_p(msvcrt.get_osfhandle(stream.fileno()))
    mode = ctypes.c_ulong()
    if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
        return False
    return bool(kernel32.SetConsoleMode(handle, mode.value | enable_vt))

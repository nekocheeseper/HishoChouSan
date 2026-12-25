"""
模組的位置規則:_src/models/<分類>/<模組>/__init__.py

模組名稱是「分類.模組」,例如 "system.restart"。
"""

import pathlib

MODELS_DIR: pathlib.Path = pathlib.Path(__file__).resolve().parents[1] / "models"
PACKAGE: str = "_src.models"


def discover() -> list[str]:
    """列出所有模組的名稱。"""
    return sorted(
        f"{path.parent.parent.name}.{path.parent.name}"
        for path in MODELS_DIR.glob("*/*/__init__.py")
    )


def import_path(name: str) -> str:
    """system.restart -> _src.models.system.restart"""
    return f"{PACKAGE}.{name}"

import json
import pathlib
from collections.abc import Callable
from typing import Any, cast

import dotenv

from .errors import ConfigError

type Reader = Callable[[pathlib.Path], dict[str, Any]]


def read_env(path: pathlib.Path) -> dict[str, Any]:
    values = dotenv.dotenv_values(path, interpolate=False, encoding="utf-8-sig")
    return {key.lower(): value for key, value in values.items() if value is not None}


def read_json(path: pathlib.Path) -> dict[str, Any]:
    text: str = path.read_text(encoding="utf-8-sig")
    if not text.strip():
        return {}
    try:
        data: Any = json.loads(text)
    except json.JSONDecodeError as e:
        raise ConfigError(f"{path.name}: JSON 格式錯誤 (第 {e.lineno} 行)") from e
    if not isinstance(data, dict):
        raise ConfigError(f"{path.name}: 最外層必須是物件 {{}}")
    return cast(dict[str, Any], data)

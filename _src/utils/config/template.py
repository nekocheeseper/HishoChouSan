"""依照 dataclass 的預設值產生設定檔。沒有預設值的必填欄位會留空,等使用者填寫。"""

import dataclasses
import json
import pathlib
from collections.abc import Callable
from typing import Any, cast

type Writer = Callable[[pathlib.Path, type[Any]], None]


def write_env(path: pathlib.Path, schema: type[Any]) -> None:
    lines = [f"{name.upper()}={_to_text(value)}" for name, value in _defaults(schema).items()]
    _create(path, "\n".join(lines))


def write_json(path: pathlib.Path, schema: type[Any]) -> None:
    _create(path, json.dumps(_defaults(schema), ensure_ascii=False, indent=4))


def _create(path: pathlib.Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # "x" 模式只會建立新檔,絕對不會蓋掉已經存在的設定
    with path.open("x", encoding="utf-8") as file:
        file.write(text + "\n")


def _defaults(schema: type[Any]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for field in dataclasses.fields(schema):
        if not field.init:
            continue
        if field.default is not dataclasses.MISSING:
            result[field.name] = field.default
        elif field.default_factory is not dataclasses.MISSING:
            result[field.name] = field.default_factory()
        else:
            result[field.name] = None
    return result


def _to_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, list):
        value = ",".join(str(item) for item in cast(list[Any], value))
    if isinstance(value, str):
        escaped = value.replace("\\", "\\\\").replace("'", "\\'")
        return f"'{escaped}'"
    return str(value)

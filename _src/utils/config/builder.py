"""把讀進來的 dict 檢查並轉換成 dataclass。"""

import dataclasses
from typing import Any, cast, get_args, get_origin, get_type_hints

from .errors import ConfigError

_TRUE: frozenset[str] = frozenset({"true", "1", "yes", "on"})
_FALSE: frozenset[str] = frozenset({"false", "0", "no", "off"})


def build[T](schema: type[T], values: dict[str, Any], *, source: str, from_text: bool) -> T:
    if not dataclasses.is_dataclass(schema):
        raise TypeError(f"{schema.__name__} 必須是 dataclass")

    fields = {field.name: field for field in dataclasses.fields(schema) if field.init}
    # .env 的 key 已經轉成小寫,這裡對應回 dataclass 的欄位名稱
    names: dict[str, str] = {(name.lower() if from_text else name): name for name in fields}

    unknown = [key for key in values if key not in names]
    if unknown:
        raise ConfigError(f"{source}: 不認識的欄位: {', '.join(unknown)}")

    required = {
        name
        for name, field in fields.items()
        if field.default is dataclasses.MISSING and field.default_factory is dataclasses.MISSING
    }
    hints = get_type_hints(schema)
    result: dict[str, Any] = {}
    for key, value in values.items():
        name = names[key]
        # 必填欄位留空等於沒有填
        if name in required and value in (None, ""):
            continue
        try:
            result[name] = _parse_text(value, hints[name]) if from_text else _check(value, hints[name])
        except ValueError as e:
            # 不輸出實際的值,避免 token 之類的機密出現在 log
            raise ConfigError(f"{source}: 欄位 '{name}' {e}") from None

    missing = [name for name in fields if name in required and name not in result]
    if missing:
        raise ConfigError(f"{source}: 請填寫必填欄位: {', '.join(missing)}")

    return schema(**result)


def _parse_text(text: str, expected: Any) -> Any:
    """把 .env 的文字轉成指定型別。list 以逗號分隔。"""
    if get_origin(expected) is list:
        (item_type,) = get_args(expected)
        return [_parse_text(item.strip(), item_type) for item in text.split(",") if item.strip()]
    if expected is str:
        return text
    if expected is bool:
        lowered = text.strip().lower()
        if lowered in _TRUE:
            return True
        if lowered in _FALSE:
            return False
        raise ValueError("必須是 true 或 false")
    if expected is int or expected is float:
        try:
            return expected(text)
        except ValueError:
            raise ValueError(f"必須是 {expected.__name__}") from None
    raise TypeError(f"不支援的設定型別: {expected}")


def _check(value: Any, expected: Any) -> Any:
    """檢查 JSON 的值是否符合指定型別。"""
    origin = get_origin(expected)
    if origin is list:
        if not isinstance(value, list):
            raise ValueError("必須是 list")
        (item_type,) = get_args(expected)
        return [_check(item, item_type) for item in cast(list[Any], value)]
    if origin is dict:
        if not isinstance(value, dict):
            raise ValueError("必須是物件")
        _, value_type = get_args(expected)
        return {key: _check(item, value_type) for key, item in cast(dict[str, Any], value).items()}
    if expected not in (str, bool, int, float):
        raise TypeError(f"不支援的設定型別: {expected}")
    if expected is float and type(value) is int:
        return float(value)
    # 用 type() 而不是 isinstance(),因為 bool 是 int 的子類別
    if type(value) is not expected:
        raise ValueError(f"必須是 {expected.__name__}")
    return value

import pathlib
from typing import Any

from . import reader, template
from .builder import build
from .errors import ConfigError


class ConfigLoader:
    """
    把 config/ 裡的檔案讀成 dataclass。

    檔案不存在時,會依照 dataclass 的預設值建立一份;已經存在的檔案不會被修改。
    沒有預設值的欄位視為必填。
    """

    def __init__(self, config_dir: str | pathlib.Path) -> None:
        self.config_dir: pathlib.Path = pathlib.Path(config_dir)

    def env[T](self, name: str, schema: type[T]) -> T:
        """讀取 <name>.env,欄位名稱不分大小寫。"""
        return self._load(self.config_dir / f"{name}.env", schema, reader.read_env, template.write_env, from_text=True)

    def json[T](self, name: str, schema: type[T]) -> T:
        """讀取 <name>.json。"""
        return self._load(self.config_dir / f"{name}.json", schema, reader.read_json, template.write_json, from_text=False)

    @staticmethod
    def _load[T](
        path: pathlib.Path,
        schema: type[T],
        read: reader.Reader,
        write_default: template.Writer,
        *,
        from_text: bool,
    ) -> T:
        try:
            if not path.exists():
                write_default(path, schema)
            values: dict[str, Any] = read(path)
        except UnicodeDecodeError as e:
            raise ConfigError(f"{path.name}: 請用 UTF-8 編碼儲存") from e
        except OSError as e:
            raise ConfigError(f"{path.name}: 無法讀取或建立 ({e.strerror})") from e
        return build(schema, values, source=path.name, from_text=from_text)

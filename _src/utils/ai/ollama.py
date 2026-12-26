import json
from collections.abc import Sequence
from typing import Any

import httpx
import ollama

from .client import AiClient, ChatMessage
from .errors import AiError

# 用 CPU 讀很長的對話時,可能要好幾分鐘才有第一個字
_TIMEOUT = httpx.Timeout(300, connect=5)


class OllamaClient(AiClient):
    def __init__(
        self,
        *,
        host: str,
        model: str,
        context_tokens: int,
        max_reply_tokens: int,
        temperature: float,
        num_thread: int,
        keep_alive: str,
    ) -> None:
        self.model = model
        self.keep_alive = keep_alive
        self.context_tokens = context_tokens
        self.max_reply_tokens = max_reply_tokens
        self.temperature = temperature
        self.num_thread = num_thread
        self._client = ollama.AsyncClient(host=host, timeout=_TIMEOUT)

    async def chat(self, messages: Sequence[ChatMessage]) -> str:
        text = (await self._request(messages, self.temperature)).strip()
        if not text:
            raise AiError("模型沒有回傳內容")
        return text

    async def choose(self, messages: Sequence[ChatMessage], options: Sequence[str]) -> str:
        # Ollama 會限制輸出符合 schema,所以只會是 options 其中之一
        text = await self._request(messages, 0, {"type": "string", "enum": list(options)})
        try:
            choice: Any = json.loads(text)
        except ValueError:
            choice = None
        if choice not in options:
            raise AiError(f"模型沒有從選項裡選擇: {text[:100]!r}")
        return choice

    async def close(self) -> None:
        await self._client.close()

    async def _request(
        self, messages: Sequence[ChatMessage], temperature: float, schema: dict[str, Any] | None = None
    ) -> str:
        parts: list[str] = []
        try:
            # 用串流接收,逾時計算的就是「多久沒有新內容」,不會誤殺很長的回覆
            stream = await self._client.chat(
                model=self.model,
                messages=[{"role": message.role, "content": message.content} for message in messages],
                stream=True,
                format=schema,
                options=ollama.Options(
                    num_ctx=self.context_tokens,
                    num_predict=self.max_reply_tokens,
                    temperature=temperature,
                    num_thread=self.num_thread,
                ),
                keep_alive=self.keep_alive,
            )
            async for part in stream:
                parts.append(part.message.content or "")
        except (httpx.ConnectError, httpx.ConnectTimeout) as e:
            raise AiError("連不到 Ollama,請確認它已經啟動") from e
        except ollama.ResponseError as e:
            raise AiError(f"Ollama 回傳錯誤: {e}") from e
        except httpx.HTTPError as e:
            raise AiError(f"與 Ollama 的連線中斷: {type(e).__name__}") from e
        return "".join(parts)

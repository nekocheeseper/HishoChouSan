# This is a work in progress.
# The testing phase will continue until the config development is complete.

import typing

from ollama import AsyncClient


class Context:
    def __init__(self):
        self.system: str | None = None
        self.user: dict[str, str] = {}
        self.assistant: dict[str, str] = {}
        self.search: str | None = None
        self.memory: str | None = None

    @classmethod
    def from_dict(cls, data):
        context = cls()

        context.system = data.get("system")
        context.user = data.get("user", {})
        context.assistant = data.get("assistant", {})
        context.search = data.get("search")
        context.memory = data.get("memory")

        return context

    def to_dict(self):
        return {
            "system": self.system,
            "user": self.user,
            "assistant": self.assistant,
            "search": self.search,
            "memory": self.memory,
        }


class Config:
    def __init__(self):
        self.model: str = "huihui_ai/deepseek-r1-abliterated:8b"
        self.messages: list[dict[str, str]] = []
        self.tools: list | None = None
        self.stream: bool = False
        self.think: str = "high"
        self.format: str | None = None
        self.options: dict[str, typing.Any] = {
                "num_ctx": 4096,
                "num_batch": 32,
                "use_mmap": True,
                "use_mlock": True,
                "num_thread": 4,
                "num_keep": 512,
                "num_predict": 1024,
                "top_k": 80,
                "top_p": 0.85,
                "typical_p": 0.7,
                "repeat_last_n": 24,
                "temperature": 0.95,
                "repeat_penalty": 1.1,
                "presence_penalty": 0.1,
                "penalize_newline": True,
                "stop": [
                    "<｜begin▁of▁sentence｜>",
                    "<｜end▁of▁sentence｜>",
                    "<｜System｜>",
                    "<｜Search｜>",
                    "<｜Memory｜>",
                    "<｜User｜>",
                    "<｜Assistant｜>",
                ],
            }
        self.keep_alive: int = 1048576

    def build_message(self, context: Context):
        self.messages.clear()
        if context.system: self.messages.append({"role": "system", "content": f"<｜System｜> \n{context.system}"})
        if context.search: self.messages.append({"role": "system", "content": f"<｜Search｜> \n{context.search}"})
        if context.memory: self.messages.append({"role": "system", "content": f"<｜Memory｜> \n{context.memory}"})
        keys = sorted(set(context.user) | set(context.assistant))
        for i in keys:
            if context.user.get(i): self.messages.append({"role": "user", "content": f"<｜User｜> \n{context.user[i]}"})
            if context.assistant.get(i): self.messages.append({"role": "assistant","content": f"<｜Assistant｜> \n{context.assistant[i]}",})


class Ai:
    def __init__(self, config: Config | None = None, context: dict[str, Context] | None = None):
        self.config: Config = config if config else Config()
        self.context = {}

        if context:
            for session, data in context.items():
                self.context[session] = Context.from_dict(data)
        self.ollama = AsyncClient()

    async def chat(self, session: str) -> str:
        context = self.context[session]
        self.config.build_message(context)
        try:
            response = await self.ollama.chat(
                model=self.config.model,
                messages=self.config.messages,
                tools=self.config.tools,
                stream=self.config.stream,
                think=self.config.think,
                format=self.config.format,
                options=self.config.options,
                keep_alive=self.config.keep_alive,
            )
        except Exception as e:
            raise RuntimeError("Failed to call Ollama") from e
        if not response:
            raise ValueError("No response received from Ollama")
        try:
            response = response.message.content
        except Exception as e:
            raise ValueError("Response does not contain expected content") from e
        if not isinstance(response, str):
            raise TypeError("Response content is not a string")
        response = response.strip()
        if response == "":
            raise ValueError("Response content is empty")
        return response

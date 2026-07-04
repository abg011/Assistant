from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any

from openai import OpenAI


@dataclass
class LLMConfig:
    base_url: str = ""
    api_key: str = ""
    model: str = ""
    max_tokens: int = 4096
    temperature: float = 0.7

    @classmethod
    def from_env(cls) -> LLMConfig:
        cfg = cls(
            base_url=os.getenv("LLM_BASE_URL", ""),
            api_key=os.getenv("LLM_API_KEY", ""),
            model=os.getenv("LLM_MODEL", ""),
            max_tokens=int(os.getenv("LLM_MAX_TOKENS", "4096")),
            temperature=float(os.getenv("LLM_TEMPERATURE", "0.7")),
        )
        if not cfg.api_key:
            raise ValueError(
                "LLM_API_KEY not set. Copy .env.example to .env and configure your provider."
            )
        if not cfg.model:
            raise ValueError("LLM_MODEL not set. Specify which model to use in .env")
        return cfg


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict[str, Any]


@dataclass
class LLMResponse:
    content: str | None = None
    tool_calls: list[ToolCall] = field(default_factory=list)
    finish_reason: str = ""
    raw: Any = None


class LLMClient:
    """Provider-agnostic LLM client using the OpenAI SDK format.

    Works with any OpenAI-compatible API: OpenAI, Groq, Ollama, OpenRouter, Together, etc.
    """

    def __init__(self, config: LLMConfig | None = None):
        self.config = config or LLMConfig.from_env()
        self._client = OpenAI(
            base_url=self.config.base_url or None,
            api_key=self.config.api_key,
        )

    def chat(
        self,
        messages: list[dict],
        system: str | None = None,
        tools: list[dict] | None = None,
    ) -> LLMResponse:
        kwargs: dict[str, Any] = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
        }

        if system:
            kwargs["messages"] = [{"role": "system", "content": system}] + messages

        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"

        response = self._client.chat.completions.create(**kwargs)
        choice = response.choices[0]

        tool_calls = []
        if choice.message.tool_calls:
            for tc in choice.message.tool_calls:
                tool_calls.append(
                    ToolCall(
                        id=tc.id,
                        name=tc.function.name,
                        arguments=json.loads(tc.function.arguments),
                    )
                )

        return LLMResponse(
            content=choice.message.content,
            tool_calls=tool_calls,
            finish_reason=choice.finish_reason or "",
            raw=choice.message,
        )

    @property
    def provider_info(self) -> str:
        return f"{self.config.model} via {self.config.base_url or 'OpenAI default'}"

"""Base class shared by every agent in WarungBrain."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from src.llm import MiMoClient


class BaseAgent(ABC):
    """Common scaffolding for LLM-backed agents."""

    name: str = "base"
    system_prompt: str = "You are a helpful assistant."

    def __init__(self, llm: MiMoClient | None = None) -> None:
        self.llm = llm or MiMoClient()

    def _chat(self, user_prompt: str, *, json_mode: bool = False) -> Any:
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        if json_mode:
            return self.llm.chat_json(messages)
        return self.llm.chat(messages)

    @abstractmethod
    def run(self, *args: Any, **kwargs: Any) -> Any:  # pragma: no cover
        ...

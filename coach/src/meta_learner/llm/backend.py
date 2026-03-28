"""Abstract LLM backend and factory."""

from __future__ import annotations

import os
from abc import ABC, abstractmethod

from pydantic import BaseModel


class Message(BaseModel):
    """A single chat message."""

    role: str  # "user" or "assistant"
    content: str


class LLMBackend(ABC):
    """Abstract interface for LLM providers."""

    @abstractmethod
    async def chat(
        self,
        system_prompt: str,
        messages: list[Message],
    ) -> str:
        """Send messages and return the assistant's response."""
        ...


def create_backend(provider: str = "") -> LLMBackend:
    """Factory to create an LLM backend from provider name.

    If provider is empty, reads META_LEARNER_LLM env var, defaulting to 'claude'.
    """
    if not provider:
        provider = os.environ.get("META_LEARNER_LLM", "claude")

    if provider == "claude":
        from meta_learner.llm.claude import ClaudeBackend

        return ClaudeBackend()
    elif provider == "openai":
        from meta_learner.llm.openai_backend import OpenAIBackend

        return OpenAIBackend()
    else:
        raise ValueError(f"Unsupported LLM backend: {provider}")

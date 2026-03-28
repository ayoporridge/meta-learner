"""Claude (Anthropic) LLM backend."""

from __future__ import annotations

import anthropic

from meta_learner.llm.backend import LLMBackend, Message


class ClaudeBackend(LLMBackend):
    """Anthropic Claude backend."""

    def __init__(self, model: str = "claude-sonnet-4-20250514") -> None:
        self.client = anthropic.AsyncAnthropic()
        self.model = model

    async def chat(
        self,
        system_prompt: str,
        messages: list[Message],
    ) -> str:
        response = await self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=system_prompt,
            messages=[{"role": m.role, "content": m.content} for m in messages],
        )
        return response.content[0].text

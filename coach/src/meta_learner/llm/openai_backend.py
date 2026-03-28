"""OpenAI LLM backend."""

from __future__ import annotations

import openai

from meta_learner.llm.backend import LLMBackend, Message


class OpenAIBackend(LLMBackend):
    """OpenAI GPT backend."""

    def __init__(self, model: str = "gpt-4o") -> None:
        self.client = openai.AsyncOpenAI()
        self.model = model

    async def chat(
        self,
        system_prompt: str,
        messages: list[Message],
    ) -> str:
        api_messages = [{"role": "system", "content": system_prompt}]
        api_messages.extend(
            {"role": m.role, "content": m.content} for m in messages
        )
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=api_messages,
        )
        return response.choices[0].message.content

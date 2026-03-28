"""Facilitator: runs interactive coaching sessions using LLM + knowledge base."""

from __future__ import annotations

from pathlib import Path

from meta_learner.core.planner import Planner
from meta_learner.llm.backend import LLMBackend, Message
from meta_learner.models import LearnerProfile

# Load prompt templates at module level
_PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


def _load_prompt(name: str) -> str:
    path = _PROMPTS_DIR / name
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""


class Facilitator:
    """Manages an interactive coaching session."""

    def __init__(
        self,
        llm: LLMBackend,
        planner: Planner,
        profile: LearnerProfile,
    ) -> None:
        self.llm = llm
        self.planner = planner
        self.profile = profile
        self.messages: list[Message] = []

    def build_system_prompt(self) -> str:
        """Construct the full system prompt from persona + profile + methods."""
        persona = _load_prompt("coach_persona.md")
        quality_bar = _load_prompt("quality_bar.md")
        methods_summary = self.planner.get_methods_summary()
        plan_context = self.planner.build_plan_prompt(self.profile)

        profile_section = (
            f"学习目标: {self.profile.learning_goal}\n"
            f"当前水平: {self.profile.current_level}\n"
            f"知识类型: {self.profile.knowledge_type}\n"
            f"可用时间: {self.profile.available_time}\n"
            f"认知特点: 工作记忆={self.profile.cognitive_traits.working_memory}, "
            f"偏好输入={self.profile.cognitive_traits.preferred_input}, "
            f"抽象舒适度={self.profile.cognitive_traits.abstraction_comfort}\n"
            f"优势: {', '.join(self.profile.history_strengths) or '待评估'}\n"
            f"弱点: {', '.join(self.profile.history_weaknesses) or '待评估'}\n"
            f"自我调节: {self.profile.meta.self_regulation}\n"
            f"动机类型: {self.profile.meta.motivation_type}"
        )

        # Replace placeholders in persona template
        full_persona = persona.replace("{methods_summary}", methods_summary)
        full_persona = full_persona.replace("{learner_profile}", profile_section)

        return f"{full_persona}\n\n{quality_bar}\n\n---\n\n## 本次教学可用方法详情\n\n{plan_context}"

    async def chat(self, user_input: str) -> str:
        """Process user input and return coach response."""
        self.messages.append(Message(role="user", content=user_input))

        response = await self.llm.chat(
            system_prompt=self.build_system_prompt(),
            messages=self.messages,
        )

        self.messages.append(Message(role="assistant", content=response))
        return response

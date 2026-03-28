import pytest
from meta_learner.core.profiler import Profiler
from meta_learner.llm.backend import LLMBackend, Message
from meta_learner.models import LearnerProfile


class FakeLLM(LLMBackend):
    """Fake LLM that returns a pre-set JSON profile."""

    def __init__(self, response: str):
        self._response = response

    async def chat(self, system_prompt: str, messages: list[Message]) -> str:
        return self._response


def test_profiler_build_system_prompt():
    profiler = Profiler(llm=FakeLLM(""))
    prompt = profiler.build_system_prompt()
    assert "学习教练" in prompt or "profiler" in prompt.lower()
    assert "learning_goal" in prompt


@pytest.mark.asyncio
async def test_profiler_extract_profile():
    fake_json = """{
        "learning_goal": "Learn Rust",
        "current_level": "beginner",
        "knowledge_type": "procedural",
        "available_time": "每天1小时",
        "cognitive_traits": {
            "working_memory": "moderate",
            "preferred_input": "visual",
            "abstraction_comfort": "low"
        },
        "history_strengths": ["类比理解强"],
        "history_weaknesses": ["复习频率不足"],
        "meta": {
            "self_regulation": "low",
            "motivation_type": "intrinsic"
        }
    }"""
    profiler = Profiler(llm=FakeLLM(fake_json))
    profile = profiler.parse_profile_from_response(fake_json)
    assert profile.learning_goal == "Learn Rust"
    assert profile.cognitive_traits.preferred_input == "visual"
    assert profile.meta.self_regulation == "low"


@pytest.mark.asyncio
async def test_profiler_extract_profile_with_markdown_wrapper():
    """LLM might wrap JSON in markdown code fences."""
    fake_json = '```json\n{"learning_goal": "Learn Go", "current_level": "intermediate"}\n```'
    profiler = Profiler(llm=FakeLLM(fake_json))
    profile = profiler.parse_profile_from_response(fake_json)
    assert profile.learning_goal == "Learn Go"
    assert profile.current_level == "intermediate"

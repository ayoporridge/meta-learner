import pytest
from pathlib import Path
from meta_learner.core.facilitator import Facilitator
from meta_learner.core.planner import Planner
from meta_learner.knowledge.loader import KnowledgeBase
from meta_learner.llm.backend import LLMBackend, Message
from meta_learner.models import LearnerProfile


class FakeLLM(LLMBackend):
    def __init__(self, response: str = "我是你的学习教练。"):
        self._response = response

    async def chat(self, system_prompt: str, messages: list[Message]) -> str:
        self.last_system_prompt = system_prompt
        self.last_messages = messages
        return self._response


@pytest.fixture
def profile():
    return LearnerProfile(
        learning_goal="Learn Rust",
        current_level="beginner",
        knowledge_type="procedural",
    )


@pytest.fixture
def facilitator(kb_path, profile):
    kb = KnowledgeBase(kb_path)
    planner = Planner(kb)
    llm = FakeLLM()
    return Facilitator(llm=llm, planner=planner, profile=profile)


def test_facilitator_build_system_prompt(facilitator):
    prompt = facilitator.build_system_prompt()
    # Should contain coach persona elements
    assert "学习教练" in prompt
    # Should contain quality bar
    assert "口语检验" in prompt
    # Should contain learner profile info
    assert "Learn Rust" in prompt
    # Should contain method content
    assert "主动回忆" in prompt or "间隔重复" in prompt


@pytest.mark.asyncio
async def test_facilitator_chat(facilitator):
    response = await facilitator.chat("你好")
    assert response == "我是你的学习教练。"
    assert len(facilitator.messages) == 2  # user + assistant


@pytest.mark.asyncio
async def test_facilitator_maintains_history(facilitator):
    await facilitator.chat("你好")
    await facilitator.chat("我想学 ownership")
    assert len(facilitator.messages) == 4  # 2 user + 2 assistant
    assert facilitator.messages[0].role == "user"
    assert facilitator.messages[1].role == "assistant"
    assert facilitator.messages[2].role == "user"
    assert facilitator.messages[2].content == "我想学 ownership"

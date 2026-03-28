import pytest
from pathlib import Path
from meta_learner.core.planner import Planner
from meta_learner.knowledge.loader import KnowledgeBase
from meta_learner.models import LearnerProfile, CognitiveTraits, LearnerMeta


@pytest.fixture
def kb(kb_path):
    return KnowledgeBase(kb_path)


@pytest.fixture
def beginner_profile():
    return LearnerProfile(
        learning_goal="Learn Rust",
        current_level="beginner",
        knowledge_type="procedural",
        available_time="每天1小时",
        cognitive_traits=CognitiveTraits(
            working_memory="moderate",
            preferred_input="visual",
            abstraction_comfort="low",
        ),
        history_strengths=["类比理解强"],
        history_weaknesses=["复习频率不足"],
        meta=LearnerMeta(self_regulation="low", motivation_type="intrinsic"),
    )


def test_planner_select_methods(kb, beginner_profile):
    planner = Planner(kb)
    selected = planner.select_methods(beginner_profile)
    assert len(selected) >= 1
    ids = [m.id for m in selected]
    assert "active-recall" in ids


def test_planner_build_plan_prompt(kb, beginner_profile):
    planner = Planner(kb)
    prompt = planner.build_plan_prompt(beginner_profile)
    assert "Learn Rust" in prompt
    assert "beginner" in prompt
    assert "间隔重复" in prompt or "主动回忆" in prompt


def test_planner_methods_summary(kb):
    planner = Planner(kb)
    summary = planner.get_methods_summary()
    assert "spaced-repetition" in summary or "间隔重复" in summary
    assert "active-recall" in summary or "主动回忆" in summary

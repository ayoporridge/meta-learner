import pytest
from meta_learner.models import (
    LearnerProfile,
    CognitiveTraits,
    LearnerMeta,
    MethodMetadata,
    SessionRecord,
)


def test_learner_profile_defaults():
    profile = LearnerProfile(learning_goal="Learn Rust")
    assert profile.learning_goal == "Learn Rust"
    assert profile.current_level == "beginner"
    assert profile.cognitive_traits.working_memory == "moderate"
    assert profile.meta.self_regulation == "moderate"


def test_learner_profile_full():
    profile = LearnerProfile(
        learning_goal="Learn Rust",
        current_level="intermediate",
        knowledge_type="procedural",
        available_time="每天1小时",
        cognitive_traits=CognitiveTraits(
            working_memory="high",
            preferred_input="visual",
            abstraction_comfort="low",
        ),
        history_strengths=["类比理解强"],
        history_weaknesses=["复习频率不足"],
        meta=LearnerMeta(
            self_regulation="low",
            motivation_type="intrinsic",
        ),
    )
    assert profile.current_level == "intermediate"
    assert profile.cognitive_traits.preferred_input == "visual"
    assert profile.history_strengths == ["类比理解强"]


def test_method_metadata_from_yaml_dict():
    data = {
        "id": "spaced-repetition",
        "name": "间隔重复",
        "name_en": "Spaced Repetition",
        "category": "memory-retention",
        "evidence_level": "strong",
        "best_for": ["factual-knowledge", "vocabulary"],
        "prerequisites": [],
        "synergies": ["active-recall"],
        "conflicts": ["massed-practice"],
        "learner_traits": {
            "learning_stage": ["beginner", "intermediate", "advanced"],
            "knowledge_type": ["declarative"],
            "time_commitment": "low",
        },
    }
    method = MethodMetadata(**data)
    assert method.id == "spaced-repetition"
    assert method.evidence_level == "strong"
    assert "active-recall" in method.synergies


def test_session_record():
    record = SessionRecord(
        goal="Learn Rust ownership",
        methods_used=["active-recall", "feynman-technique"],
        concepts_covered=["ownership", "borrowing"],
        duration_minutes=45,
        notes="Struggled with lifetime annotations",
    )
    assert record.duration_minutes == 45
    assert record.session_id  # auto-generated
    assert record.timestamp   # auto-generated

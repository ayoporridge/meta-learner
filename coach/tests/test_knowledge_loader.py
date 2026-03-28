import pytest
from pathlib import Path
from meta_learner.knowledge.loader import KnowledgeBase


@pytest.fixture
def kb_path():
    """Path to the knowledge-base directory."""
    return Path(__file__).parent.parent.parent / "knowledge-base"


def test_load_all_methods(kb_path):
    kb = KnowledgeBase(kb_path)
    methods = kb.load_all_methods()
    assert len(methods) >= 2
    ids = [m.id for m in methods]
    assert "spaced-repetition" in ids
    assert "active-recall" in ids


def test_load_method_by_id(kb_path):
    kb = KnowledgeBase(kb_path)
    method = kb.get_method("spaced-repetition")
    assert method is not None
    assert method.id == "spaced-repetition"
    assert method.evidence_level == "strong"
    assert "active-recall" in method.synergies


def test_load_method_not_found(kb_path):
    kb = KnowledgeBase(kb_path)
    method = kb.get_method("nonexistent-method")
    assert method is None


def test_get_method_content(kb_path):
    kb = KnowledgeBase(kb_path)
    content = kb.get_method_content("spaced-repetition")
    assert "README" in content
    assert "practice-guide" in content
    assert "间隔重复" in content["README"]


def test_get_methods_for_profile(kb_path):
    kb = KnowledgeBase(kb_path)
    matched = kb.get_methods_for_traits(
        knowledge_type="declarative",
        learning_stage="beginner",
    )
    assert len(matched) >= 1
    ids = [m.id for m in matched]
    assert "spaced-repetition" in ids

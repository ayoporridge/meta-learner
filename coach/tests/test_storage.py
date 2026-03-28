import pytest
from meta_learner.models import LearnerProfile, SessionRecord
from meta_learner.storage.profile import ProfileStore
from meta_learner.storage.history import HistoryStore


def test_profile_store_save_and_load(tmp_data_dir):
    store = ProfileStore(tmp_data_dir)
    profile = LearnerProfile(
        learning_goal="Learn Rust",
        current_level="beginner",
    )
    store.save(profile)
    loaded = store.load()
    assert loaded is not None
    assert loaded.learning_goal == "Learn Rust"
    assert loaded.current_level == "beginner"


def test_profile_store_load_empty(tmp_data_dir):
    store = ProfileStore(tmp_data_dir)
    loaded = store.load()
    assert loaded is None


def test_profile_store_overwrite(tmp_data_dir):
    store = ProfileStore(tmp_data_dir)
    store.save(LearnerProfile(learning_goal="Learn Rust"))
    store.save(LearnerProfile(learning_goal="Learn Go", current_level="intermediate"))
    loaded = store.load()
    assert loaded.learning_goal == "Learn Go"
    assert loaded.current_level == "intermediate"


def test_history_store_add_and_list(tmp_data_dir):
    store = HistoryStore(tmp_data_dir)
    record = SessionRecord(
        goal="Learn ownership",
        methods_used=["active-recall"],
        concepts_covered=["ownership"],
        duration_minutes=30,
    )
    store.add(record)
    records = store.list_recent(limit=10)
    assert len(records) == 1
    assert records[0].goal == "Learn ownership"


def test_history_store_list_recent_ordering(tmp_data_dir):
    store = HistoryStore(tmp_data_dir)
    r1 = SessionRecord(goal="Session 1", duration_minutes=10)
    r2 = SessionRecord(goal="Session 2", duration_minutes=20)
    store.add(r1)
    store.add(r2)
    records = store.list_recent(limit=10)
    assert len(records) == 2
    assert records[0].goal == "Session 2"


def test_history_store_empty(tmp_data_dir):
    store = HistoryStore(tmp_data_dir)
    records = store.list_recent(limit=10)
    assert records == []

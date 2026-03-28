import pytest
from pathlib import Path


@pytest.fixture
def tmp_data_dir(tmp_path):
    """Temporary directory simulating ~/.meta-learner/."""
    return tmp_path / "meta-learner"


@pytest.fixture
def kb_path():
    """Path to the knowledge-base directory."""
    return Path(__file__).parent.parent.parent / "knowledge-base"

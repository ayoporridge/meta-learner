"""Local storage for learner profile."""

from pathlib import Path

import yaml

from meta_learner.models import LearnerProfile


class ProfileStore:
    """Read/write learner profile to ~/.meta-learner/profile.yaml."""

    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.profile_path = data_dir / "profile.yaml"

    def save(self, profile: LearnerProfile) -> None:
        """Save profile to disk."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        with open(self.profile_path, "w", encoding="utf-8") as f:
            yaml.dump(
                profile.model_dump(),
                f,
                allow_unicode=True,
                default_flow_style=False,
            )

    def load(self) -> LearnerProfile | None:
        """Load profile from disk. Returns None if no profile exists."""
        if not self.profile_path.exists():
            return None
        with open(self.profile_path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        if not data:
            return None
        return LearnerProfile(**data)

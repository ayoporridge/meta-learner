"""Data models for meta-learner."""

from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field


class CognitiveTraits(BaseModel):
    """Learner's cognitive characteristics, inferred through conversation."""

    working_memory: Literal["low", "moderate", "high"] = "moderate"
    preferred_input: Literal["visual", "verbal", "kinesthetic"] = "verbal"
    abstraction_comfort: Literal["low", "moderate", "high"] = "moderate"


class LearnerMeta(BaseModel):
    """Metacognitive characteristics."""

    self_regulation: Literal["low", "moderate", "high"] = "moderate"
    motivation_type: Literal["intrinsic", "extrinsic"] = "intrinsic"


class LearnerProfile(BaseModel):
    """Complete learner profile, built up through coaching conversations."""

    learning_goal: str
    current_level: Literal["beginner", "intermediate", "advanced"] = "beginner"
    knowledge_type: Literal["declarative", "procedural", "conceptual"] = "declarative"
    available_time: str = ""
    cognitive_traits: CognitiveTraits = Field(default_factory=CognitiveTraits)
    history_strengths: list[str] = Field(default_factory=list)
    history_weaknesses: list[str] = Field(default_factory=list)
    meta: LearnerMeta = Field(default_factory=LearnerMeta)


class MethodLearnerTraits(BaseModel):
    """Which learner traits a method is best suited for."""

    learning_stage: list[str] = Field(default_factory=list)
    knowledge_type: list[str] = Field(default_factory=list)
    time_commitment: Literal["low", "moderate", "high"] = "moderate"


class MethodMetadata(BaseModel):
    """Structured metadata for a learning method, loaded from metadata.yaml."""

    id: str
    name: str
    name_en: str
    category: str
    evidence_level: Literal["strong", "moderate", "emerging"]
    best_for: list[str] = Field(default_factory=list)
    prerequisites: list[str] = Field(default_factory=list)
    synergies: list[str] = Field(default_factory=list)
    conflicts: list[str] = Field(default_factory=list)
    learner_traits: MethodLearnerTraits = Field(default_factory=MethodLearnerTraits)


class SessionRecord(BaseModel):
    """Record of a single coaching session."""

    session_id: str = Field(default_factory=lambda: uuid4().hex[:12])
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    goal: str
    methods_used: list[str] = Field(default_factory=list)
    concepts_covered: list[str] = Field(default_factory=list)
    duration_minutes: int = 0
    notes: str = ""

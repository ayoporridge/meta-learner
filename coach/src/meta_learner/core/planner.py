"""Planner: selects learning methods and builds coaching context based on learner profile."""

from __future__ import annotations

from meta_learner.knowledge.loader import KnowledgeBase
from meta_learner.models import LearnerProfile, MethodMetadata


class Planner:
    """Selects methods from knowledge base and constructs the coaching prompt."""

    def __init__(self, kb: KnowledgeBase) -> None:
        self.kb = kb

    def select_methods(self, profile: LearnerProfile) -> list[MethodMetadata]:
        """Select methods that match the learner's traits.

        Returns all matching methods sorted by relevance (evidence_level).
        """
        all_methods = self.kb.load_all_methods()
        scored: list[tuple[int, MethodMetadata]] = []

        for method in all_methods:
            score = 0
            traits = method.learner_traits

            # Match learning stage
            if profile.current_level in traits.learning_stage:
                score += 2

            # Match knowledge type
            if profile.knowledge_type in traits.knowledge_type:
                score += 2

            # Bonus for strong evidence
            if method.evidence_level == "strong":
                score += 1

            # Only include if at least some match
            if score > 0:
                scored.append((score, method))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [method for _, method in scored]

    def get_methods_summary(self) -> str:
        """Generate a summary of all available methods for the system prompt."""
        methods = self.kb.load_all_methods()
        lines: list[str] = []
        for m in methods:
            lines.append(
                f"- **{m.name} ({m.name_en})** [{m.evidence_level}]: "
                f"适合 {', '.join(m.best_for)}。"
                f"协同: {', '.join(m.synergies) or '无'}。"
                f"冲突: {', '.join(m.conflicts) or '无'}。"
            )
        return "\n".join(lines)

    def build_plan_prompt(self, profile: LearnerProfile) -> str:
        """Build the coaching context with selected methods and their content."""
        selected = self.select_methods(profile)

        lines: list[str] = []
        lines.append(f"## 学习目标: {profile.learning_goal}")
        lines.append(f"## 学习者水平: {profile.current_level}")
        lines.append(f"## 知识类型: {profile.knowledge_type}")
        lines.append(f"## 可用时间: {profile.available_time}")
        lines.append("")
        lines.append("## 推荐方法（按匹配度排序）:")
        lines.append("")

        for method in selected:
            lines.append(f"### {method.name} ({method.name_en})")
            content = self.kb.get_method_content(method.id)
            if "practice-guide" in content:
                lines.append(content["practice-guide"])
            if "pitfalls" in content:
                lines.append(content["pitfalls"])
            lines.append("")

        return "\n".join(lines)

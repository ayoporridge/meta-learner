"""Loads learning method metadata and content from the knowledge-base directory."""

from pathlib import Path

import yaml

from meta_learner.models import MethodMetadata


class KnowledgeBase:
    """Reads and queries the knowledge-base directory."""

    def __init__(self, kb_path: Path) -> None:
        self.kb_path = kb_path
        self.methods_path = kb_path / "methods"

    def load_all_methods(self) -> list[MethodMetadata]:
        """Load metadata for all methods in the knowledge base."""
        methods: list[MethodMetadata] = []
        if not self.methods_path.exists():
            return methods
        for method_dir in sorted(self.methods_path.iterdir()):
            meta_file = method_dir / "metadata.yaml"
            if meta_file.exists():
                with open(meta_file) as f:
                    data = yaml.safe_load(f)
                methods.append(MethodMetadata(**data))
        return methods

    def get_method(self, method_id: str) -> MethodMetadata | None:
        """Load metadata for a specific method by ID."""
        meta_file = self.methods_path / method_id / "metadata.yaml"
        if not meta_file.exists():
            return None
        with open(meta_file) as f:
            data = yaml.safe_load(f)
        return MethodMetadata(**data)

    def get_method_content(self, method_id: str) -> dict[str, str]:
        """Load all markdown content for a method. Returns {filename_stem: content}."""
        method_dir = self.methods_path / method_id
        content: dict[str, str] = {}
        if not method_dir.exists():
            return content
        for md_file in sorted(method_dir.glob("*.md")):
            content[md_file.stem] = md_file.read_text(encoding="utf-8")
        return content

    def get_methods_for_traits(
        self,
        knowledge_type: str = "",
        learning_stage: str = "",
    ) -> list[MethodMetadata]:
        """Return methods matching the given learner traits."""
        all_methods = self.load_all_methods()
        matched: list[MethodMetadata] = []
        for method in all_methods:
            traits = method.learner_traits
            type_match = (
                not knowledge_type or knowledge_type in traits.knowledge_type
            )
            stage_match = (
                not learning_stage or learning_stage in traits.learning_stage
            )
            if type_match and stage_match:
                matched.append(method)
        return matched

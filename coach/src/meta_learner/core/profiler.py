"""Profiler: assesses learner through conversation and builds a LearnerProfile."""

from __future__ import annotations

import json
import re

from meta_learner.llm.backend import LLMBackend, Message
from meta_learner.models import LearnerProfile

PROFILER_SYSTEM_PROMPT = """\
你是一位学习教练的诊断模块。你的任务是通过自然对话了解学习者，建立他们的学习画像。

## 对话策略

1. 先问学习目标：「你想学什么？」
2. 了解当前水平：「你之前接触过相关内容吗？到什么程度？」
3. 了解学习条件：「你每天大概能花多少时间学习？」
4. 探测认知特点：通过对话自然推断，不要直接问「你的工作记忆如何」
   - 如果他们能用类比解释复杂概念 → abstraction_comfort: high
   - 如果他们偏好看图/视频 → preferred_input: visual
   - 如果他们提到经常忘记复习 → self_regulation: low
5. 了解学习历史：「你之前学新东西的时候，什么方式最有效？哪里容易卡住？」

## 输出

当你收集到足够信息后（通常 3-5 轮对话），回复一个 JSON 对象。这个 JSON 必须严格符合以下格式：

```json
{
    "learning_goal": "string",
    "current_level": "beginner|intermediate|advanced",
    "knowledge_type": "declarative|procedural|conceptual",
    "available_time": "string",
    "cognitive_traits": {
        "working_memory": "low|moderate|high",
        "preferred_input": "visual|verbal|kinesthetic",
        "abstraction_comfort": "low|moderate|high"
    },
    "history_strengths": ["string"],
    "history_weaknesses": ["string"],
    "meta": {
        "self_regulation": "low|moderate|high",
        "motivation_type": "intrinsic|extrinsic"
    }
}
```

在收集信息的过程中，正常用中文对话。只在最后总结时输出 JSON。
在对话过程中，每条回复的最后用 `[PROFILING]` 标记你还在收集信息，用 `[PROFILE_COMPLETE]` 标记你已经准备好输出 JSON。
"""


class Profiler:
    """Builds a LearnerProfile through LLM-driven conversation."""

    def __init__(self, llm: LLMBackend) -> None:
        self.llm = llm

    def build_system_prompt(self) -> str:
        """Return the system prompt for the profiling conversation."""
        return PROFILER_SYSTEM_PROMPT

    async def chat(
        self, messages: list[Message]
    ) -> str:
        """Send profiling conversation to LLM and return response."""
        return await self.llm.chat(
            system_prompt=self.build_system_prompt(),
            messages=messages,
        )

    def is_profile_complete(self, response: str) -> bool:
        """Check if the LLM has signaled profiling is done."""
        return "[PROFILE_COMPLETE]" in response

    def parse_profile_from_response(self, response: str) -> LearnerProfile:
        """Extract LearnerProfile from LLM response containing JSON."""
        # Strip markdown code fences if present
        json_match = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", response, re.DOTALL)
        if json_match:
            json_str = json_match.group(1).strip()
        else:
            # Try to find raw JSON object
            brace_match = re.search(r"\{.*\}", response, re.DOTALL)
            if brace_match:
                json_str = brace_match.group(0)
            else:
                raise ValueError("No JSON found in LLM response")

        data = json.loads(json_str)
        return LearnerProfile(**data)

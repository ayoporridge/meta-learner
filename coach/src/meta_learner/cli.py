"""CLI entry point for meta-learner."""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.markdown import Markdown

from meta_learner.knowledge.loader import KnowledgeBase
from meta_learner.storage.profile import ProfileStore
from meta_learner.storage.history import HistoryStore

app = typer.Typer(
    name="meta-learner",
    help="AI-powered learning coach based on cognitive science",
)
methods_app = typer.Typer(help="Browse the learning methods knowledge base")
profile_app = typer.Typer(help="Manage your learner profile")
app.add_typer(methods_app, name="methods")
app.add_typer(profile_app, name="profile")

console = Console()


def _get_kb_path() -> Path:
    env_path = os.environ.get("META_LEARNER_KB_PATH")
    if env_path:
        return Path(env_path)
    # Default: knowledge-base/ relative to repo root
    return Path(__file__).parent.parent.parent.parent / "knowledge-base"


def _get_data_dir() -> Path:
    env_path = os.environ.get("META_LEARNER_DATA_DIR")
    if env_path:
        return Path(env_path)
    return Path.home() / ".meta-learner"


# --- methods commands ---


@methods_app.command("list")
def methods_list() -> None:
    """List all available learning methods."""
    kb = KnowledgeBase(_get_kb_path())
    methods = kb.load_all_methods()
    if not methods:
        console.print("[yellow]知识库为空。[/yellow]")
        return
    for m in methods:
        evidence_color = {
            "strong": "green",
            "moderate": "yellow",
            "emerging": "red",
        }.get(m.evidence_level, "white")
        console.print(
            f"  [{evidence_color}]●[/{evidence_color}] "
            f"[bold]{m.name}[/bold] ({m.name_en}) "
            f"[dim][{m.evidence_level}][/dim]  "
            f"适合: {', '.join(m.best_for)}"
        )


@methods_app.command("show")
def methods_show(method_id: str) -> None:
    """Show details of a specific learning method."""
    kb = KnowledgeBase(_get_kb_path())
    method = kb.get_method(method_id)
    if not method:
        console.print(f"[red]找不到方法: {method_id}[/red]")
        return
    content = kb.get_method_content(method_id)
    console.print(f"\n[bold]{method.name} ({method.name_en})[/bold]")
    console.print(f"证据强度: {method.evidence_level}")
    console.print(f"适合: {', '.join(method.best_for)}")
    console.print(f"协同: {', '.join(method.synergies) or '无'}")
    console.print(f"冲突: {', '.join(method.conflicts) or '无'}")
    console.print()
    if "README" in content:
        console.print(Markdown(content["README"]))


# --- profile commands ---


@profile_app.command("show")
def profile_show() -> None:
    """Show your current learner profile."""
    store = ProfileStore(_get_data_dir())
    profile = store.load()
    if not profile:
        console.print("[yellow]还没有学习者画像。运行 `meta-learner coach` 开始创建。[/yellow]")
        return
    console.print(f"[bold]学习目标:[/bold] {profile.learning_goal}")
    console.print(f"[bold]当前水平:[/bold] {profile.current_level}")
    console.print(f"[bold]知识类型:[/bold] {profile.knowledge_type}")
    console.print(f"[bold]可用时间:[/bold] {profile.available_time}")
    console.print(f"[bold]认知特点:[/bold]")
    console.print(f"  工作记忆: {profile.cognitive_traits.working_memory}")
    console.print(f"  偏好输入: {profile.cognitive_traits.preferred_input}")
    console.print(f"  抽象舒适度: {profile.cognitive_traits.abstraction_comfort}")
    console.print(f"[bold]优势:[/bold] {', '.join(profile.history_strengths) or '待评估'}")
    console.print(f"[bold]弱点:[/bold] {', '.join(profile.history_weaknesses) or '待评估'}")


# --- coach command ---


@app.command("coach")
def coach(
    mode: str = typer.Option("", help="教练模式: deep-dive, roundtable, rank 等"),
    topic: str = typer.Argument("", help="学习主题"),
) -> None:
    """Start an interactive coaching session."""
    asyncio.run(_coach_async(mode, topic))


async def _coach_async(mode: str, topic: str) -> None:
    from meta_learner.core.profiler import Profiler
    from meta_learner.core.planner import Planner
    from meta_learner.core.facilitator import Facilitator
    from meta_learner.llm.backend import create_backend, Message

    kb = KnowledgeBase(_get_kb_path())
    data_dir = _get_data_dir()
    profile_store = ProfileStore(data_dir)
    llm = create_backend()

    profile = profile_store.load()

    # If no profile, run profiler first
    if not profile:
        console.print("[bold green]🎓 你好！我是你的学习教练。[/bold green]")
        console.print("在开始之前，我想先了解一下你。\n")

        profiler = Profiler(llm=llm)
        profiler_messages: list[Message] = []

        # If topic was provided, use it as first message
        if topic:
            first_msg = f"我想学 {topic}"
        else:
            first_msg = ""

        while True:
            if first_msg:
                user_input = first_msg
                console.print(f"[blue]你:[/blue] {user_input}")
                first_msg = ""
            else:
                try:
                    user_input = console.input("[blue]你:[/blue] ")
                except (EOFError, KeyboardInterrupt):
                    console.print("\n[dim]再见！[/dim]")
                    return

            if not user_input.strip():
                continue

            profiler_messages.append(Message(role="user", content=user_input))
            response = await profiler.chat(profiler_messages)

            if profiler.is_profile_complete(response):
                try:
                    profile = profiler.parse_profile_from_response(response)
                    profile_store.save(profile)
                    console.print("\n[green]✅ 学习者画像已建立！[/green]\n")
                    break
                except (ValueError, Exception):
                    # If parsing fails, continue conversation
                    clean_response = response.replace("[PROFILE_COMPLETE]", "").strip()
                    console.print(f"[green]🎓:[/green] {clean_response}\n")
                    profiler_messages.append(
                        Message(role="assistant", content=clean_response)
                    )
            else:
                clean_response = response.replace("[PROFILING]", "").strip()
                console.print(f"[green]🎓:[/green] {clean_response}\n")
                profiler_messages.append(
                    Message(role="assistant", content=clean_response)
                )

    # Now start coaching
    planner = Planner(kb)
    facilitator = Facilitator(llm=llm, planner=planner, profile=profile)

    console.print(f"[bold green]🎓 准备好了！[/bold green]目标: {profile.learning_goal}")
    console.print("[dim]输入 /quit 退出，/profile 查看画像[/dim]\n")

    # If topic was provided and we already had a profile, use as first message
    if topic:
        response = await facilitator.chat(f"我想学 {topic}")
        console.print(f"[green]🎓:[/green] {response}\n")

    while True:
        try:
            user_input = console.input("[blue]你:[/blue] ")
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]下次继续！[/dim]")
            return

        if not user_input.strip():
            continue

        if user_input.strip() == "/quit":
            console.print("[dim]下次继续！[/dim]")
            return

        if user_input.strip() == "/profile":
            profile_show()
            continue

        response = await facilitator.chat(user_input)
        console.print(f"[green]🎓:[/green] {response}\n")

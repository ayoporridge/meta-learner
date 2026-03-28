import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from meta_learner.llm.backend import LLMBackend, Message, create_backend
from meta_learner.llm.claude import ClaudeBackend
from meta_learner.llm.openai_backend import OpenAIBackend


def test_message_model():
    msg = Message(role="user", content="Hello")
    assert msg.role == "user"
    assert msg.content == "Hello"


def test_create_backend_claude():
    with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"}):
        backend = create_backend("claude")
        assert isinstance(backend, ClaudeBackend)


def test_create_backend_openai():
    with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
        backend = create_backend("openai")
        assert isinstance(backend, OpenAIBackend)


def test_create_backend_invalid():
    with pytest.raises(ValueError, match="Unsupported LLM backend"):
        create_backend("invalid-backend")


@pytest.mark.asyncio
async def test_claude_backend_chat():
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="I am the coach.")]
    mock_client.messages.create = AsyncMock(return_value=mock_response)

    backend = ClaudeBackend.__new__(ClaudeBackend)
    backend.client = mock_client
    backend.model = "claude-sonnet-4-20250514"

    result = await backend.chat(
        system_prompt="You are a coach.",
        messages=[Message(role="user", content="Hi")],
    )
    assert result == "I am the coach."
    mock_client.messages.create.assert_called_once()


@pytest.mark.asyncio
async def test_openai_backend_chat():
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.choices = [MagicMock(message=MagicMock(content="I am the coach."))]
    mock_client.chat.completions.create = AsyncMock(return_value=mock_response)

    backend = OpenAIBackend.__new__(OpenAIBackend)
    backend.client = mock_client
    backend.model = "gpt-4o"

    result = await backend.chat(
        system_prompt="You are a coach.",
        messages=[Message(role="user", content="Hi")],
    )
    assert result == "I am the coach."

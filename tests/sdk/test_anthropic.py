"""Tests for AnthropicProvider — HTTP client is mocked throughout."""

from unittest.mock import MagicMock, patch
import pytest

from magun_mini.sdk.message import Message, MessageRole, ToolCall, ToolResult, ToolSchema
from magun_mini.sdk.anthropic import (
    AnthropicProvider,
    _serialise_messages,
    _serialise_tools,
    _parse_response,
)


# ── _serialise_messages ───────────────────────────────────────────────────────

def test_serialise_skips_system():
    msgs = [Message(role=MessageRole.SYSTEM, content="you are an agent")]
    assert _serialise_messages(msgs) == []


def test_serialise_user_text():
    msgs = [Message(role=MessageRole.USER, content="hello")]
    result = _serialise_messages(msgs)
    assert result == [{"role": "user", "content": "hello"}]


def test_serialise_assistant_text():
    msgs = [Message(role=MessageRole.ASSISTANT, content="hi")]
    result = _serialise_messages(msgs)
    assert result == [{"role": "assistant", "content": "hi"}]


def test_serialise_assistant_tool_calls():
    calls = [ToolCall(id="c1", name="read", input={"path": "a.py"})]
    msgs = [Message(role=MessageRole.ASSISTANT, content=calls)]
    result = _serialise_messages(msgs)
    assert result[0]["role"] == "assistant"
    assert result[0]["content"][0]["type"] == "tool_use"
    assert result[0]["content"][0]["id"] == "c1"
    assert result[0]["content"][0]["name"] == "read"


def test_serialise_tool_results():
    results = [ToolResult(tool_call_id="c1", content="file text", is_error=False)]
    msgs = [Message(role=MessageRole.TOOL, content=results)]
    result = _serialise_messages(msgs)
    assert result[0]["role"] == "user"
    assert result[0]["content"][0]["type"] == "tool_result"
    assert result[0]["content"][0]["tool_use_id"] == "c1"
    assert result[0]["content"][0]["is_error"] is False


def test_serialise_tool_result_error():
    results = [ToolResult(tool_call_id="c2", content="not found", is_error=True)]
    msgs = [Message(role=MessageRole.TOOL, content=results)]
    result = _serialise_messages(msgs)
    assert result[0]["content"][0]["is_error"] is True


# ── _serialise_tools ──────────────────────────────────────────────────────────

def test_serialise_tools():
    tools = [
        ToolSchema(name="bash", description="Run a command.", input_schema={"type": "object"})
    ]
    result = _serialise_tools(tools)
    assert result[0]["name"] == "bash"
    assert result[0]["description"] == "Run a command."


# ── _parse_response ───────────────────────────────────────────────────────────

def _make_text_response(text: str) -> MagicMock:
    block = MagicMock()
    block.type = "text"
    block.text = text
    response = MagicMock()
    response.content = [block]
    return response


def _make_tool_use_response(tool_id: str, name: str, inp: dict) -> MagicMock:
    block = MagicMock()
    block.type = "tool_use"
    block.id = tool_id
    block.name = name
    block.input = inp
    response = MagicMock()
    response.content = [block]
    return response


def test_parse_text_response():
    msg = _parse_response(_make_text_response("hello"))
    assert msg.role == MessageRole.ASSISTANT
    assert msg.content == "hello"


def test_parse_tool_use_response():
    msg = _parse_response(_make_tool_use_response("c1", "read", {"path": "x.py"}))
    assert msg.role == MessageRole.ASSISTANT
    assert isinstance(msg.content, list)
    assert msg.content[0].name == "read"
    assert msg.content[0].id == "c1"


# ── AnthropicProvider (mocked client) ─────────────────────────────────────────

@patch("magun_mini.sdk.anthropic.AnthropicProvider.__init__", lambda self, **kw: None)
def _make_provider() -> AnthropicProvider:
    p = AnthropicProvider.__new__(AnthropicProvider)
    p.model = "claude-sonnet-4-6"
    p._client = MagicMock()
    return p


def test_complete_returns_text_message():
    provider = _make_provider()
    provider._client.messages.create.return_value = _make_text_response("done")

    msg = provider.complete(
        messages=[Message(role=MessageRole.USER, content="go")],
        tools=[],
        system="be helpful",
    )
    assert msg.role == MessageRole.ASSISTANT
    assert msg.content == "done"


def test_complete_returns_tool_call_message():
    provider = _make_provider()
    provider._client.messages.create.return_value = _make_tool_use_response(
        "c1", "bash", {"command": "ls"}
    )

    msg = provider.complete(
        messages=[Message(role=MessageRole.USER, content="list files")],
        tools=[],
        system="be helpful",
    )
    assert isinstance(msg.content, list)
    assert msg.content[0].name == "bash"


def test_complete_passes_system_and_model():
    provider = _make_provider()
    provider._client.messages.create.return_value = _make_text_response("ok")

    provider.complete(
        messages=[Message(role=MessageRole.USER, content="hi")],
        tools=[],
        system="custom system prompt",
    )

    call_kwargs = provider._client.messages.create.call_args.kwargs
    assert call_kwargs["system"] == "custom system prompt"
    assert call_kwargs["model"] == "claude-sonnet-4-6"

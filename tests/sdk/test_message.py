"""Tests for Message, ToolCall, ToolResult serialisation round-trips."""

import pytest
from magun_mini.sdk.message import (
    Message,
    MessageRole,
    ToolCall,
    ToolResult,
    ToolSchema,
)


# ── ToolCall ──────────────────────────────────────────────────────────────────

def test_toolcall_roundtrip():
    tc = ToolCall(id="call_1", name="read", input={"path": "/tmp/foo.py"})
    assert ToolCall.from_dict(tc.to_dict()) == tc


# ── ToolResult ────────────────────────────────────────────────────────────────

def test_toolresult_roundtrip():
    tr = ToolResult(tool_call_id="call_1", content="file contents", is_error=False)
    assert ToolResult.from_dict(tr.to_dict()) == tr


def test_toolresult_error_flag_roundtrip():
    tr = ToolResult(tool_call_id="call_2", content="file not found", is_error=True)
    restored = ToolResult.from_dict(tr.to_dict())
    assert restored.is_error is True


# ── Message (text) ────────────────────────────────────────────────────────────

def test_message_text_roundtrip():
    msg = Message(role=MessageRole.USER, content="hello world")
    restored = Message.from_dict(msg.to_dict())
    assert restored.role == MessageRole.USER
    assert restored.content == "hello world"


def test_message_metadata_not_lost():
    msg = Message(
        role=MessageRole.ASSISTANT,
        content="ok",
        metadata={"ext_state": {"key": "value"}},
    )
    restored = Message.from_dict(msg.to_dict())
    assert restored.metadata == {"ext_state": {"key": "value"}}


# ── Message (tool calls) ──────────────────────────────────────────────────────

def test_message_toolcalls_roundtrip():
    calls = [
        ToolCall(id="c1", name="read", input={"path": "a.py"}),
        ToolCall(id="c2", name="bash", input={"command": "ls"}),
    ]
    msg = Message(role=MessageRole.ASSISTANT, content=calls)
    restored = Message.from_dict(msg.to_dict())
    assert isinstance(restored.content, list)
    assert len(restored.content) == 2
    assert restored.content[0] == calls[0]
    assert restored.content[1] == calls[1]


# ── Message (tool results) ────────────────────────────────────────────────────

def test_message_toolresults_roundtrip():
    results = [
        ToolResult(tool_call_id="c1", content="# code", is_error=False),
        ToolResult(tool_call_id="c2", content="err", is_error=True),
    ]
    msg = Message(role=MessageRole.TOOL, content=results)
    restored = Message.from_dict(msg.to_dict())
    assert isinstance(restored.content, list)
    assert restored.content[0] == results[0]
    assert restored.content[1] == results[1]


# ── ToolSchema ────────────────────────────────────────────────────────────────

def test_toolschema_to_dict():
    schema = ToolSchema(
        name="read",
        description="Read a file.",
        input_schema={"type": "object", "properties": {"path": {"type": "string"}}},
    )
    d = schema.to_dict()
    assert d["name"] == "read"
    assert d["input_schema"]["type"] == "object"

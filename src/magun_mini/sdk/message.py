"""Core message types for the provider-agnostic SDK.

These are the only types that flow between the agent loop, tools, and
model providers. `metadata` on Message is never forwarded to any model —
it is strictly for internal use (session state, extension data).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class MessageRole(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


@dataclass
class ToolCall:
    """A tool invocation requested by the model."""

    id: str
    name: str
    input: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "name": self.name, "input": self.input}

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> ToolCall:
        return cls(id=d["id"], name=d["name"], input=d["input"])


@dataclass
class ToolResult:
    """The result of running a tool, keyed back to the ToolCall by id."""

    tool_call_id: str
    content: str
    is_error: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "tool_call_id": self.tool_call_id,
            "content": self.content,
            "is_error": self.is_error,
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> ToolResult:
        return cls(
            tool_call_id=d["tool_call_id"],
            content=d["content"],
            is_error=d.get("is_error", False),
        )


@dataclass
class ToolSchema:
    """Provider-agnostic description of a tool the model can call."""

    name: str
    description: str
    input_schema: dict[str, Any]  # JSON Schema

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema,
        }


@dataclass
class Message:
    """A single message in a conversation.

    content is either:
    - str  — plain text (user, assistant, system)
    - list[ToolCall]   — model requesting tool invocations
    - list[ToolResult] — tool results being returned to the model

    metadata is never sent to any model provider.
    """

    role: MessageRole
    content: str | list[ToolCall] | list[ToolResult]
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        if isinstance(self.content, str):
            content_serialised: Any = self.content
        elif self.content and isinstance(self.content[0], ToolCall):
            content_serialised = [tc.to_dict() for tc in self.content]  # type: ignore[union-attr]
        else:
            content_serialised = [tr.to_dict() for tr in self.content]  # type: ignore[union-attr]

        return {
            "role": self.role.value,
            "content": content_serialised,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> Message:
        role = MessageRole(d["role"])
        raw = d["content"]

        if isinstance(raw, str):
            content: str | list[ToolCall] | list[ToolResult] = raw
        elif isinstance(raw, list) and raw and "tool_call_id" in raw[0]:
            content = [ToolResult.from_dict(item) for item in raw]
        elif isinstance(raw, list) and raw and "name" in raw[0]:
            content = [ToolCall.from_dict(item) for item in raw]
        else:
            content = raw if isinstance(raw, str) else json.dumps(raw)

        return cls(role=role, content=content, metadata=d.get("metadata", {}))

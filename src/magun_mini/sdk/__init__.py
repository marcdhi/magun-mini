"""Provider-agnostic SDK for magun-mini.

Public surface:
    Message, MessageRole, ToolCall, ToolResult, ToolSchema  — core types
    BaseProvider                                             — ABC for providers
    AnthropicProvider                                        — Anthropic/Claude
"""

from .message import Message, MessageRole, ToolCall, ToolResult, ToolSchema
from .provider import BaseProvider
from .anthropic import AnthropicProvider

__all__ = [
    "Message",
    "MessageRole",
    "ToolCall",
    "ToolResult",
    "ToolSchema",
    "BaseProvider",
    "AnthropicProvider",
]

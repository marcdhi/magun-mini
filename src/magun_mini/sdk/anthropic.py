"""Anthropic provider — wraps the anthropic SDK."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from .message import Message, MessageRole, ToolCall, ToolResult, ToolSchema
from .provider import BaseProvider


def _serialise_messages(messages: list[Message]) -> list[dict[str, Any]]:
    """Convert Message list to the format Anthropic's API expects.

    - system messages are handled separately (passed as the `system` param)
    - tool (ToolResult) messages become role=user with tool_result content blocks
    - assistant messages with ToolCalls become role=assistant with tool_use blocks
    """
    out: list[dict[str, Any]] = []
    for msg in messages:
        if msg.role == MessageRole.SYSTEM:
            continue  # handled via the `system` param

        if msg.role == MessageRole.TOOL:
            # ToolResult messages → user turn with tool_result content blocks
            results = msg.content
            if not isinstance(results, list):
                raise ValueError("TOOL message content must be list[ToolResult]")
            out.append({
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": r.tool_call_id,
                        "content": r.content,
                        "is_error": r.is_error,
                    }
                    for r in results  # type: ignore[union-attr]
                ],
            })

        elif msg.role == MessageRole.ASSISTANT and isinstance(msg.content, list):
            # ToolCall messages → assistant turn with tool_use content blocks
            out.append({
                "role": "assistant",
                "content": [
                    {
                        "type": "tool_use",
                        "id": tc.id,
                        "name": tc.name,
                        "input": tc.input,
                    }
                    for tc in msg.content  # type: ignore[union-attr]
                ],
            })

        else:
            out.append({"role": msg.role.value, "content": msg.content})

    return out


def _serialise_tools(tools: list[ToolSchema]) -> list[dict[str, Any]]:
    return [
        {
            "name": t.name,
            "description": t.description,
            "input_schema": t.input_schema,
        }
        for t in tools
    ]


def _parse_response(response: Any) -> Message:
    """Turn an Anthropic Message response into our Message type."""
    tool_calls: list[ToolCall] = []
    text_parts: list[str] = []

    for block in response.content:
        if block.type == "tool_use":
            tool_calls.append(ToolCall(id=block.id, name=block.name, input=block.input))
        elif block.type == "text":
            text_parts.append(block.text)

    if tool_calls:
        return Message(role=MessageRole.ASSISTANT, content=tool_calls)

    return Message(role=MessageRole.ASSISTANT, content="\n".join(text_parts))


class AnthropicProvider(BaseProvider):
    """Anthropic Claude provider.

    Requires the `anthropic` package:  pip install anthropic
    Picks up ANTHROPIC_API_KEY from the environment automatically.
    """

    def __init__(self, model: str = "claude-sonnet-4-6", **client_kwargs: Any):
        try:
            import anthropic as _anthropic
        except ImportError as e:
            raise ImportError(
                "The 'anthropic' package is required for AnthropicProvider. "
                "Install it with: pip install anthropic"
            ) from e

        self.model = model
        self._client = _anthropic.Anthropic(**client_kwargs)

    def complete(
        self,
        messages: list[Message],
        tools: list[ToolSchema],
        system: str,
        **kwargs: object,
    ) -> Message:
        response = self._client.messages.create(
            model=self.model,
            system=system,
            messages=_serialise_messages(messages),
            tools=_serialise_tools(tools) if tools else [],
            max_tokens=kwargs.pop("max_tokens", 8096),  # type: ignore[arg-type]
            **kwargs,
        )
        return _parse_response(response)

    def stream(
        self,
        messages: list[Message],
        tools: list[ToolSchema],
        system: str,
        **kwargs: object,
    ) -> Iterator[str]:
        with self._client.messages.stream(
            model=self.model,
            system=system,
            messages=_serialise_messages(messages),
            tools=_serialise_tools(tools) if tools else [],
            max_tokens=kwargs.pop("max_tokens", 8096),  # type: ignore[arg-type]
            **kwargs,
        ) as stream:
            for delta in stream.text_stream:
                yield delta

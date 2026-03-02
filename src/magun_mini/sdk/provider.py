"""BaseProvider — the contract every model provider must implement."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterator

from .message import Message, ToolSchema


class BaseProvider(ABC):
    """Abstract base for any model provider (Anthropic, OpenAI, etc.).

    Providers translate between magun_mini's Message types and whatever
    the upstream API expects. Nothing outside this package should import
    from `anthropic` or `openai` directly.
    """

    model: str

    @abstractmethod
    def complete(
        self,
        messages: list[Message],
        tools: list[ToolSchema],
        system: str,
        **kwargs: object,
    ) -> Message:
        """Send messages and return the full response as a single Message."""
        ...

    @abstractmethod
    def stream(
        self,
        messages: list[Message],
        tools: list[ToolSchema],
        system: str,
        **kwargs: object,
    ) -> Iterator[str]:
        """Send messages and yield text deltas as they arrive.

        Tool calls are NOT streamed — if the model returns tool calls,
        raise StopIteration after all deltas so the loop can call complete()
        to get the full structured response.
        """
        ...

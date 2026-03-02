"""Extension system for magun-mini.

Extensions can:
- Register additional tools for the LLM
- Persist state across sessions
- Render custom TUI components
- Respond to slash commands
"""

from .base import Extension, ExtensionRegistry

__all__ = ["Extension", "ExtensionRegistry"]

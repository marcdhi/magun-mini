"""Base classes for the magun-mini extension system."""


class Extension:
    """Base class for all magun-mini extensions.

    An extension can:
    - Register tools for the LLM via `tools`
    - Handle slash commands via `commands`
    - Persist state to the session via `state`
    - Render TUI components via `render`
    """

    name: str = ""
    description: str = ""


class ExtensionRegistry:
    """Manages loaded extensions."""

    def __init__(self):
        self._extensions: dict[str, Extension] = {}

    def register(self, ext: Extension) -> None:
        self._extensions[ext.name] = ext

    def get(self, name: str) -> Extension | None:
        return self._extensions.get(name)

    def all(self) -> list[Extension]:
        return list(self._extensions.values())

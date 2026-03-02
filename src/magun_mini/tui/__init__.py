"""Terminal UI components for magun-mini.

Extensions can render custom TUI components directly in the terminal:
spinners, progress bars, interactive file pickers, data tables, preview panes.
"""

from .renderer import TUIRenderer

__all__ = ["TUIRenderer"]

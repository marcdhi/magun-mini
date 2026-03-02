"""TUI renderer — manages terminal output for the agent and extensions."""


class TUIRenderer:
    """Renders output to the terminal.

    Extensions can call into this to display spinners, progress bars,
    file pickers, data tables, and custom panes.
    """

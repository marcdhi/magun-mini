"""Core agent loop."""

from .session import Session
from .tools import CORE_TOOLS
from .extensions import ExtensionRegistry
from .sdk.provider import BaseProvider
from .tui.renderer import TUIRenderer


class Agent:
    """The magun-mini agent.

    Tiny core: a system prompt, four tools, and an extension registry.
    Everything else is extensions.
    """

    def __init__(
        self,
        provider: BaseProvider,
        session: Session,
        extensions: ExtensionRegistry | None = None,
        tui: TUIRenderer | None = None,
    ):
        self.provider = provider
        self.session = session
        self.extensions = extensions or ExtensionRegistry()
        self.tui = tui or TUIRenderer()
        self.tools = list(CORE_TOOLS)

    def run(self, prompt: str) -> str:
        raise NotImplementedError

"""Session management — sessions are trees, not flat histories.

A session can be branched (e.g. to fix a broken tool in a side-quest
without consuming context in the main session), navigated, and rewound.
Each node stores model messages plus custom metadata used by extensions.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from .sdk.message import Message


@dataclass
class SessionNode:
    id: str
    messages: list[Message] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    parent: SessionNode | None = None
    children: list[SessionNode] = field(default_factory=list)

    def branch(self, node_id: str) -> SessionNode:
        child = SessionNode(id=node_id, parent=self)
        self.children.append(child)
        return child


@dataclass
class Session:
    root: SessionNode
    current: SessionNode

    @classmethod
    def new(cls, session_id: str) -> Session:
        root = SessionNode(id=session_id)
        return cls(root=root, current=root)

    def branch(self, node_id: str) -> SessionNode:
        child = self.current.branch(node_id)
        return child

    def checkout(self, node: SessionNode) -> None:
        self.current = node

# magun-mini

A minimal coding agent with a tiny core and a powerful extension system.

## Philosophy

magun-mini has the shortest system prompt of any coding agent and only four tools: **Read**, **Write**, **Edit**, **Bash**. It makes up for its tiny core with an extension system that lets extensions persist state across sessions.

The core idea: if you want the agent to do something it doesn't do yet, you don't download an extension — you ask the agent to extend itself.

## Features

- **Tiny core** — four tools, short system prompt, nothing more
- **Extension system** — register tools, handle slash commands, persist state, render TUI components
- **Session trees** — branch sessions for side-quests, rewind and summarize
- **Multi-provider SDK** — not locked to any single model provider
- **TUI components** — spinners, progress bars, file pickers, data tables, preview panes
- **Hot reload** — write extension code, reload, test in a loop

## Installation

```bash
pip install magun-mini
```

## Usage

```bash
magun
```

```python
from magun_mini import Agent
from magun_mini.session import Session

session = Session.new("my-session")
agent = Agent(provider=..., session=session)
```

## Extending magun-mini

```python
from magun_mini.extensions import Extension

class MyExtension(Extension):
    name = "my-ext"
    description = "Does something useful."
```

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
```

## License

MIT — Mardav Gandhi

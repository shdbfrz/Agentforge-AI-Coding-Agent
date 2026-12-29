# AgentForge — AI Coding Agent

AgentForge is a terminal-first AI coding assistant built with **Python**, the **OpenAI SDK** and **scikit-learn**. It combines interactive coding workflows with LLM-powered tool use, staged file changes, and approval-based review. A Telegram mode is also included for interacting with the agent through a bot.

## Features

- **Agent mode** — an LLM-powered agent with workspace tools and a review flow for proposed changes.
- **Plan mode** — turn a goal into steps, select which steps to run, and review staged changes before applying them.
- **Ask mode** — read-only questions about your codebase, with optional Markdown export.
- **ML code search** — TF-IDF and cosine similarity rank relevant code chunks.
- **Diff-based review** — inspect staged changes and approve or reject them.
- **CLI interface** — choose a workflow from a terminal menu.
- **Telegram integration** — optional owner-only bot with Approve/Reject buttons.
- **OpenAI-compatible providers** — OpenRouter by default, or Gemini through configuration.
- **Optional web search** — powered by Firecrawl.

## Demo

Creating a file from Telegram: the agent proposes a diff, and the file is written only after approval.

![AgentForge Telegram demo](docs/demo-telegram.png)

Try it from the terminal:

```bash
agentforge agent "Create hello.py that prints Hello" --dir demo   # review the diff, type y
python demo/hello.py                                              # Hello
agentforge ask "What does hello.py do?" --dir demo
```

## Architecture & workflow

```mermaid
flowchart TD
    U[User] --> E[CLI entry point: cli.py]
    E --> W[Wakeup menu]
    W --> C[CLI mode]
    W --> T[Telegram mode]

    C --> A[Agent mode]
    C --> P[Plan mode]
    C --> Q[Ask mode]

    A --> L[Agent loop: agent.py]
    P --> PL[Plan and step selection] --> L
    Q --> L
    T --> L

    L <--> M[LLM API]
    L --> WS[Workspace tools: tools.py]
    WS --> R[TF-IDF search: retriever.py]
    WS --> WEB[Firecrawl web search]
    WS --> ST[Staged changes]
    ST --> RV[Diff review]
    RV -->|Approve| AP[Write files]
    RV -->|Reject| CL[Discard changes]
```

### Workflow details

1. **Startup:** Run `agentforge`. The menu lets you choose CLI or Telegram.
2. **Agent mode:** Enter a goal. File changes are staged and written only after you approve the diff. Shell commands ask for confirmation before they run.
3. **Plan mode:** Generate a plan, select steps, then review the staged changes.
4. **Ask mode:** Uses read-only tools and web search. Saving the answer as Markdown requires approval.
5. **Telegram mode:** Use `/agent`, `/ask`, `/plan` and `/run`. Shell commands are disabled here.

### Main code areas

| Path | Responsibility |
|---|---|
| `agentforge/cli.py` | Entry point, menu, modes and approval prompts |
| `agentforge/agent.py` | LLM client, tool schemas, agent loop, planning and skills |
| `agentforge/tools.py` | Workspace tools, web search and staged changes |
| `agentforge/retriever.py` | Code chunking and TF-IDF ranking |
| `agentforge/telegram_bot.py` | Telegram handlers and approvals |
| `tests/` | Automated tests |

> **Safety note:** Approval gates reduce accidental changes but are not a substitute for backups or sandboxing. Approved shell commands are not sandboxed.

## Tech stack

- Python
- OpenAI Python SDK (with OpenRouter or Gemini)
- scikit-learn
- Rich and argparse for the CLI
- python-telegram-bot
- Firecrawl API
- python-dotenv
- pytest

## Requirements

- Python 3.10 or newer
- An API key and a model ID that supports tool calling
- Optional: a Telegram bot token and your numeric Telegram user ID
- Optional: a Firecrawl API key

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/shdbfrz/Agentforge-AI-Coding-Agent.git
cd Agentforge-AI-Coding-Agent
```

### 2. Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

### 3. Configure environment variables

Create a `.env` file in the project root.

```dotenv
OPENROUTER_API_KEY=your_api_key
OPENROUTER_DEFAULT_MODEL=your_model_id

# Optional: set only for Gemini or another compatible provider
LLM_BASE_URL=

# Optional: Telegram mode
TELEGRAM_BOT_TOKEN=
TELEGRAM_OWNER_ID=

# Optional: web search
FIRECRAWL_API_KEY=

# Optional: folders of Markdown instructions
SKILLS_DIRS=skills
```

For Gemini, set `LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/` and put your Gemini key in `OPENROUTER_API_KEY`.

Do not commit `.env` or real API keys.

### 4. Start AgentForge

```bash
agentforge --dir demo
```

### 5. Run the tests

```bash
pytest
```

## Configuration

| Variable | Required | Purpose |
|---|---|---|
| `OPENROUTER_API_KEY` | Yes | LLM API key |
| `OPENROUTER_DEFAULT_MODEL` | Yes | Model used by the agent |
| `LLM_BASE_URL` | No | Alternative OpenAI-compatible endpoint |
| `TELEGRAM_BOT_TOKEN` | Telegram mode | Token from BotFather |
| `TELEGRAM_OWNER_ID` | Telegram mode | The only user allowed to control the bot |
| `FIRECRAWL_API_KEY` | Web search | Firecrawl authentication |
| `SKILLS_DIRS` | No | Additional instruction folders |

## Safety notes

- Try the agent in a test folder first.
- Inspect diffs and shell commands before approving them.
- Code the agent reads is sent to your model provider.
- Never publish API keys in code, logs, screenshots or commits.

## Current limitations

- Model quality, latency and cost depend on the provider.
- TF-IDF matches words, not meaning.
- The agent cannot run or search its staged edits before approval.
- Web content and files can contain prompt injection.

## Roadmap ideas

- Embedding-based retrieval with evaluation.
- Docker sandbox for shell commands.
- Streaming responses and token tracking.
- CI checks.

## Contributing

Issues and pull requests are welcome. For changes involving file operations or tool execution, explain the behavior and how it was tested.

## License

No license has been specified yet. Until a license is added, all rights remain with the copyright holder.

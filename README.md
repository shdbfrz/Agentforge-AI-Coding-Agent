# AgentForge

A terminal-first AI coding agent in Python. It reads and searches your codebase, proposes changes as diffs, and writes nothing until you approve.

## Features
- **Agent mode:** LLM tool calling to read, search, edit and run commands
- **Plan mode:** generates a plan and runs only the steps you choose
- **Ask mode:** read-only codebase questions, with optional Markdown export
- **ML code search:** TF-IDF and cosine similarity (scikit-learn)
- **Approval first:** diff review for edits, confirmation for shell commands
- **Telegram bot:** owner-only, with Approve/Reject buttons
- **Extras:** Firecrawl web search and Markdown skills

## Quick start
Requires Python 3.10+.

```bash
git clone https://github.com/shdbfrz/Agentforge-AI-Coding-Agent.git
cd Agentforge-AI-Coding-Agent
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
cp .env.example .env             # add your keys
pytest
agentforge
```

## Configuration
| Variable | Required | Purpose |
|---|---|---|
| `OPENROUTER_API_KEY` | Yes | LLM API key (OpenRouter or Gemini) |
| `OPENROUTER_DEFAULT_MODEL` | Yes | Model ID with tool calling |
| `LLM_BASE_URL` | No | Set for Gemini or another OpenAI-compatible API |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_OWNER_ID` | No | Telegram mode |
| `FIRECRAWL_API_KEY` | No | Web search |
| `SKILLS_DIRS` | No | Folders of `.md` instructions |

For Gemini: `LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/`

## Usage
```bash
agentforge ask "How does approval work?" --dir .
agentforge agent "Create add.py with an add function" --dir demo
agentforge plan "Build a calculator with tests" --dir demo
agentforge telegram --dir demo
```

## Safety
File tools are limited to the workspace and skip `.env`. Approved shell commands are **not** sandboxed, so read them before approving. Code the agent reads is sent to your model provider.

## Docs
- [Architecture](docs/architecture.md)
- [Project guide and interview Q&A](docs/projects.md)
# Architecture

```mermaid
flowchart TD
    U[User] --> CLI[cli.py]
    U --> TG[telegram_bot.py]
    CLI --> A[agent.py: tool loop]
    TG --> A
    A <--> LLM[LLM API]
    A --> W[tools.py: Workspace]
    W --> R[retriever.py: TF-IDF]
    W --> F[(Project files)]
    W --> WEB[Firecrawl]
    W --> S[Staged changes]
    S -->|user approves| F
```

## Components
| File | Responsibility |
|---|---|
| `cli.py` | Menu, modes, approval prompts |
| `agent.py` | LLM client, tool schemas, agent loop, planning, skills |
| `tools.py` | File, search, web and shell tools; staged writes |
| `retriever.py` | Chunking and ranking code |
| `telegram_bot.py` | Owner-only bot and button approval |

## Request flow
1. The goal and system prompt (plus skills) go to the LLM with tool schemas.
2. The LLM requests a tool; the agent runs it and returns the result.
3. This repeats until the LLM answers, up to 15 steps.
4. Staged files are shown as diffs and written only if approved.

## Retrieval
Files are split into 40-line chunks with a 10-line overlap, vectorised with TF-IDF, and ranked by cosine similarity. The top 4 matches are returned. The index is rebuilt on each search.

## Safety design
- Paths are resolved and must stay inside the workspace.
- Ask and planning are read-only, enforced by a tool allow-list.
- Shell commands need confirmation, time out after 60 seconds, and are disabled in Telegram.

## Limitations
- Shell commands are not sandboxed.
- Commands and search see files on disk, not staged edits.
- Files and web results can contain prompt injection.
- Only `.env` is excluded by name, so other secret files can be read.
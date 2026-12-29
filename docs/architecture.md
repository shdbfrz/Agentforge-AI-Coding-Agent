# AgentForge Architecture

## 1. In one line
You give a goal, an LLM asks for tools, AgentForge runs them, and file changes are saved only after you approve.

## 2. Layers

```mermaid
flowchart TD
    subgraph Interface
        CLI[cli.py]
        TG[telegram_bot.py]
    end
    subgraph Brain
        AG[agent.py]
        LLM[LLM API]
    end
    subgraph Tools
        WS[tools.py Workspace]
        RT[retriever.py]
    end
    subgraph Outside
        FS[(Project files)]
        WEB[Firecrawl]
        SH[Shell]
    end
    CLI --> AG
    TG --> AG
    AG <--> LLM
    AG --> WS
    WS --> RT
    RT --> FS
    WS --> FS
    WS --> WEB
    WS --> SH
```

| Layer | Job |
|---|---|
| Interface | Takes your input and asks for approval |
| Brain | Runs the conversation with the model |
| Tools | The only actions the model can request |
| Outside | Files, web and terminal |

The model never touches your computer directly. It only returns a tool name and arguments.

## 3. Components

**`cli.py`** reads the command, loads `.env`, shows the menu, runs the chosen mode and asks `y/N` for diffs and commands.

**`agent.py`** creates the API client, defines the tool schemas, runs the agent loop, loads skills and handles planning.

**`tools.py`** holds the `Workspace` class. It checks paths, runs tools and keeps staged changes in memory.

**`retriever.py`** splits files into chunks and ranks them for a query.

**`telegram_bot.py`** accepts commands from one owner and shows Approve/Reject buttons.

## 4. Tools

| Tool | What it does | Ask mode | Limit |
|---|---|---|---|
| `list_files` | Lists files | Yes | 200 files |
| `read_file` | Reads a file | Yes | First 20,000 characters |
| `search_code` | Finds relevant code | Yes | Top 4 chunks |
| `web_search` | Searches the web | Yes | 5 results |
| `write_file` | Stages a new file version | No | Replaces the whole file |
| `run_command` | Runs a shell command | No | 60 s, last 8,000 characters |

## 5. Request flow

```mermaid
sequenceDiagram
    actor U as User
    participant C as CLI
    participant A as Agent loop
    participant M as LLM
    participant W as Workspace
    U->>C: goal
    C->>A: run
    A->>M: messages and tool schemas
    M-->>A: tool call
    A->>W: execute tool
    W-->>A: result
    A->>M: tool result
    M-->>A: final answer
    A-->>C: answer
    C->>U: show diff
    U->>C: approve or reject
    C->>W: apply or discard
```

The loop repeats for each tool call, up to 15 model turns. Tool errors are sent back to the model so it can correct itself.

## 6. Modes
- **Agent:** all tools.
- **Plan:** a read-only call makes the plan, you select steps, and each step runs with all tools. Diffs are reviewed after the selected steps.
- **Ask:** read-only tools. The answer can be saved as Markdown after approval.

## 7. Change approval

```mermaid
flowchart LR
    A[write_file] --> B[Held in memory]
    B --> C[Show diff]
    C -->|Approve| D[Write to disk]
    C -->|Reject| E[Discard]
```

Shell commands are different: they ask for confirmation and then run immediately.

## 8. Code search
1. Collect supported text files, skipping `.git`, `.env`, `.venv`, `node_modules`, symlinks and files over 200 KB.
2. Split them into 40-line chunks with 10 lines of overlap.
3. Convert the chunks and the query into TF-IDF vectors.
4. Return the 4 closest chunks by cosine similarity.

The index is rebuilt on every search: simple and current, but slow for large projects.

## 9. Telegram flow
`/agent`, `/ask`, `/plan` and `/run` reach the same agent loop, run in a background thread. Only the owner ID is accepted. Each changed file gets its own buttons, and long diffs are attached as a file. Shell commands are disabled.

## 10. Configuration
`.env` supplies the API key, model, base URL, Telegram settings, Firecrawl key and skill folders. Skill files are added to the system prompt.

## 11. Security

| Risk | Current protection | Gap |
|---|---|---|
| Access outside the project | Resolved path check | Shell commands are not limited |
| Secret leakage | `.env` denied to file tools | Other secret files are readable |
| Unwanted edits | Diff approval | Depends on careful review |
| Prompt injection | Human approval | Not detected automatically |
| Strangers using the bot | Owner ID check | A stolen bot token is still dangerous |

## 12. Limitations and next steps

| Limitation | Improvement |
|---|---|
| Large files can lose content when rewritten | Exact-replace edit tool |
| Staged edits cannot be tested | Temporary workspace copy |
| Keyword-based search | Embeddings with evaluation |
| Commands are not sandboxed | Docker sandbox |
| No saved conversation | Session history |

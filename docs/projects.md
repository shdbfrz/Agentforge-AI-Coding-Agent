# AgentForge: Project and Interview Guide

## 1. Problem and application
AI coding tools can change code faster than people can check it. AgentForge is a terminal agent that shows every file change as a diff and waits for approval. Uses: understanding an unfamiliar codebase, small fixes, boilerplate, tests and planning.

## 2. Scaffolding

```text
agentforge-python/
├── agentforge/            # application package
│   ├── __init__.py        # marks the folder as a Python package
│   ├── cli.py             # entry point, menu, modes, approval prompts
│   ├── agent.py           # LLM client, tool schemas, agent loop, planning, skills
│   ├── tools.py           # Workspace: files, search, web, shell, staged diffs
│   ├── retriever.py       # code chunking and TF-IDF ranking
│   └── telegram_bot.py    # owner-only bot with Approve/Reject buttons
├── docs/                  # architecture.md, projects.md, demo image
├── skills/                # Markdown rules added to the system prompt
├── tests/
│   ├── test_agent.py      # sandbox, approval, search, read-only mode
│   └── test_features.py   # step selection, skills, web key, Telegram owner
├── .env.example           # variable names without secrets
├── .gitignore             # keeps .env and .venv out of Git
├── pyproject.toml         # dependencies and the `agentforge` command
└── README.md              # setup and usage
```

**Why this structure?** Each file has one job. The CLI and Telegram share one agent loop, so a new interface needs no new agent logic.

## 3. Tech stack

| Tech | What it is | Common uses | Why in AgentForge |
|---|---|---|---|
| Python | Programming language | AI, web, automation | Strong AI/ML libraries |
| OpenAI SDK | Client for chat model APIs | Chatbots, agents | Same code works with OpenRouter and Gemini |
| Tool calling | Model asks your code to run a function | Agents, assistants | Lets the model read and edit files |
| scikit-learn | ML library | Classification, clustering, text features | TF-IDF and cosine similarity for code search |
| difflib | Standard-library text comparison | Diffs | Shows changes before approval |
| pathlib | Path handling | File tools | Keeps file access inside the workspace |
| subprocess | Runs system commands | Automation | Runs approved commands |
| argparse | Command-line parsing | CLI tools | Modes and `--dir` |
| Rich | Terminal formatting | CLI apps | Readable Markdown and diffs |
| python-telegram-bot | Telegram Bot API library | Bots, alerts | Remote control with buttons |
| asyncio | Concurrency with async/await | Bots, servers | Keeps the bot responsive while the agent works |
| Firecrawl | Web search and scraping API | Research, data collection | Current information |
| python-dotenv | Loads `.env` | Configuration | Keeps secrets out of code |
| pytest | Testing framework | Unit tests | Checks safety behaviour |

## 4. Real-world use: an open-source contribution

**Step 1. Fork and clone** (fork on GitHub first)
```powershell
cd C:\Users\Lenovo\Downloads
git clone https://github.com/YOUR_USERNAME/PROJECT.git
cd PROJECT
git remote add upstream https://github.com/ORIGINAL_OWNER/PROJECT.git
git switch -c fix-short-name
```

**Step 2. Open the agent in that repo.** In VS Code use *Terminal > New Terminal* inside the cloned folder.
```powershell
C:\Users\Lenovo\Downloads\agentforge-python\.venv\Scripts\agentforge.exe --dir .
```
Keys are read from AgentForge's own `.env`. For skills, set `SKILLS_DIRS` there to the full path of the `skills` folder.

**Step 3. Understand the project** (choose `ask`)
- `Read README.md and CONTRIBUTING.md. How do I set up and test this project?`
- `Which files handle <feature in the issue>?`

**Step 4. Plan** (choose `plan`)
- `Fix this issue: <paste issue text>. Include a test.`

Select one or a few steps at a time.

**Step 5. Edit** (choose `agent`)
- `Fix <function> in <file>. Follow the existing style. Change nothing else.`

Read the diff. Type `y` only if you understand it.

**Step 6. Verify yourself**
```powershell
git diff
pytest
```
Use the project's own setup and test commands, in that project's own virtual environment. Running a stranger's code is a risk, so read it first.

**Step 7. Submit**
```powershell
git add <changed files>
git commit -m "Fix: short description"
git push -u origin fix-short-name
```
Open a pull request, explain the change and testing, and follow the project's policy on AI assistance.

**Warning:** `read_file` returns only the first 20,000 characters, and `write_file` replaces the whole file. Do not let the agent edit a larger file, or content can be lost. Use `ask` for guidance and edit it by hand.

## 5. Interview questions

### Basics
1. **Explain your project.** A terminal coding agent: an LLM uses tools to read, search and edit code, and I approve changes as diffs.
2. **Agent vs chatbot?** An agent picks tools, sees results and loops until done.
3. **Walk me through one request.** Goal and tool schemas go to the model; it requests a tool; my code runs it; the result goes back; repeat until a final answer.
4. **What are the three modes?** Agent can edit, Plan splits work into chosen steps, Ask is read-only.

### LLM and agent
5. **How does tool calling work?** The model returns a tool name and JSON arguments. It never executes anything itself.
6. **What is in the message history?** System, user, assistant tool calls and tool results, linked by `tool_call_id`.
7. **What if a tool fails?** The error goes back to the model so it can correct itself.
8. **What if it calls a forbidden tool?** An allow-list rejects it, even if the model asks.
9. **How do you stop endless loops?** A limit of 15 steps per goal.
10. **How do you switch providers?** `LLM_BASE_URL`, the key and the model name.
11. **How do you handle hallucinated code?** Diff review and tests. It reduces the risk but does not remove it.
12. **What is a skill here?** Markdown instructions appended to the system prompt.

### Retrieval and ML
13. **What is TF-IDF?** It weights words that are frequent in one chunk but rare across chunks.
14. **What is cosine similarity?** It compares the direction of two vectors, so length matters less.
15. **Why `linear_kernel`?** TF-IDF vectors are normalised, so the dot product equals cosine similarity.
16. **Why chunk with overlap?** 40 lines with 10 shared, to keep context at boundaries.
17. **Why not embeddings?** TF-IDF is local and free but misses synonyms.
18. **How would you evaluate search?** Write query and correct-file pairs, then measure recall@4 and MRR.

### Design and security
19. **How is path traversal blocked?** Resolve the path and require it to be inside the root.
20. **How are secrets protected?** `.env` is denied to file tools. Other secret files and approved commands can still expose data.
21. **What is prompt injection?** Text in a file or web page that tries to instruct the model. Human approval limits damage.
22. **Why staged writes?** Nothing reaches disk before review.
23. **How are commands controlled?** Confirmation, 60-second timeout, output trimmed, disabled in Telegram.
24. **How is the bot secured?** Only the configured numeric user ID is accepted.
25. **Why `asyncio.to_thread`?** The LLM call is blocking; a thread keeps the bot's event loop free.
26. **How do you avoid overlapping bot tasks?** New commands are refused while one is running or awaiting approval.

### Testing and improvement
27. **How did you test it?** Seven pytest tests, plus manual runs through Telegram.
28. **How do you test an agent without an API?** A fake client returns scripted tool calls.
29. **Biggest limitation?** Whole-file writes with truncated reads can lose content in large files.
30. **How would you fix it?** Add an exact-replace edit tool, paged reads and a test for large files.
31. **How would you scale it?** Cache the index, limit context, stream responses and track tokens.
32. **How would you sandbox commands?** A container with no secrets, limited network and resources.
33. **Why are staged edits untestable?** Commands read the disk. A temporary workspace copy would solve it.
34. **Did you use AI to build it?** Answer truthfully, then explain what you ran, tested, changed and understand.

## 6. FAQ

**Does it work without internet?** No. Search is local, but the model is an API.

**Is it free?** Free tiers exist, with limits.

**Can it push to GitHub?** Only through a shell command you approve. Doing it yourself is safer.

**Which languages can it search?** Python, TypeScript, JavaScript, Java, C++, Markdown, JSON, TOML and YAML files.

**Does my code leave my computer?** Content the agent reads is sent to the model provider.

**Why does the bot not reply?** Check that it is running and the owner ID is correct.

**Where do changes go?** Into the folder given by `--dir` (the current folder by default).

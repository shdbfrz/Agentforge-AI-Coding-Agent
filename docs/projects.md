# Project Guide

## Problem and application
AI coding tools can change files faster than people can check them. AgentForge keeps a human approval step. It can help with understanding a codebase, small edits, boilerplate and planning tasks.

## Demo
1. `agentforge ask "What files are here?" --dir demo`
2. `agentforge agent "Create add.py that adds two numbers" --dir demo`
3. Review the diff and type `y`.
4. `agentforge plan "Add tests for add.py" --dir demo`

## Scaffolding
```text
agentforge-python/
├── agentforge/
│   ├── __init__.py
│   ├── agent.py
│   ├── cli.py
│   ├── retriever.py
│   ├── telegram_bot.py
│   └── tools.py
├── docs/
├── skills/
├── tests/
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## Tech stack and why
| Tech | Why |
|---|---|
| Python | Strong AI/ML ecosystem |
| OpenAI SDK | Works with OpenRouter and Gemini by changing the base URL |
| scikit-learn | Lightweight local search, no embedding API cost |
| Rich | Readable diffs and Markdown in the terminal |
| python-telegram-bot | Remote use with buttons |
| Firecrawl | Current information from the web |
| python-dotenv | Keeps keys out of code |
| pytest | Automated tests |

## Interview questions

**1. What makes this an agent, not a chatbot?**
The model chooses tools, sees their results and continues in a loop until it finishes.

**2. How does tool calling work?**
I send JSON schemas. The model returns a tool name and arguments; my code runs it. The model never runs anything itself.

**3. Why TF-IDF instead of embeddings?**
It is simple, local and free. It matches words, not meaning, so embeddings are the next improvement.

**4. Why overlapping chunks?**
So context at a chunk boundary is less likely to be lost.

**5. How do you prevent path traversal?**
I resolve the path and check that it is still inside the workspace.

**6. How do you stop unwanted changes?**
Writes are held in memory and applied only after diff approval.

**7. Is it fully secure?**
No. Approved shell commands are unrestricted and prompt injection is possible. A container sandbox would help.

**8. How do you avoid infinite loops?**
The loop stops after 15 steps.

**9. How is it tested?**
Seven tests cover the sandbox, approval, search, read-only mode, skills and Telegram ownership. A fake client avoids real API calls in the agent test.

**10. What would you improve?**
Embedding search with evaluation, index caching, a Docker sandbox, streaming and token tracking.

**11. Did you use AI to build it?**
Answer truthfully: say you used AI assistance, then explain what you ran, tested, changed and understand.
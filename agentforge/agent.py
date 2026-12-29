"""LLM tool-calling loop."""
import json
import os
from pathlib import Path

from openai import OpenAI

SYSTEM = ("You are AgentForge, a coding agent. Search and read code before editing. "
          "write_file needs the complete new file content. Be concise.")


def _schema(name, desc, *args):
    return {"type": "function", "function": {
        "name": name, "description": desc,
        "parameters": {"type": "object", "required": list(args),
                       "properties": {a: {"type": "string"} for a in args}}}}


READ = [_schema("list_files", "List files under a directory", "path"),
        _schema("read_file", "Read a file", "path"),
        _schema("search_code", "Semantic-style ranked search over the codebase", "query"),
        _schema("web_search", "Search the web", "query")]
WRITE = [_schema("write_file", "Stage a new version of a file", "path", "content"),
         _schema("run_command", "Run a shell command (user must approve)", "command")]


def load_skills():
    """Markdown instructions from SKILLS_DIRS (separated by ':' or ';' on Windows)."""
    files = [f for d in os.getenv("SKILLS_DIRS", "").split(os.pathsep) if d
             for f in sorted(Path(d).rglob("*.md"))]
    return "\n\n".join(f.read_text(errors="ignore") for f in files)[:20000]


def make_plan(client, model, goal, ws):
    plan = run(client, model, "Reply only with a short plan, one step per line, "
               f"no numbering, for: {goal}", ws, lambda t: False, read_only=True)
    return [s.strip() for s in plan.splitlines() if s.strip()]


def pick_steps(steps, picked):
    if picked.strip() == "all":
        return steps
    nums = [int(n) for n in picked.split(",") if n.strip().isdigit()]
    return [steps[n - 1] for n in nums if 0 < n <= len(steps)]


def make_client():
    key, model = os.getenv("OPENROUTER_API_KEY"), os.getenv("OPENROUTER_DEFAULT_MODEL")
    if not key or not model:
        raise SystemExit("Set OPENROUTER_API_KEY and OPENROUTER_DEFAULT_MODEL in .env")
    return OpenAI(base_url=os.getenv("LLM_BASE_URL") or "https://openrouter.ai/api/v1", api_key=key), model


def run(client, model, goal, ws, confirm, read_only=False, max_steps=15):
    tools = READ if read_only else READ + WRITE
    allowed = {t["function"]["name"] for t in tools}
    messages = [{"role": "system", "content": f"{SYSTEM}\n\n{load_skills()}".strip()}, {"role": "user", "content": goal}]
    for _ in range(max_steps):
        msg = client.chat.completions.create(
            model=model, messages=messages, tools=tools).choices[0].message
        if not msg.tool_calls:
            return msg.content or ""
        messages.append(msg.model_dump(exclude_none=True))
        for call in msg.tool_calls:
            name = call.function.name
            try:
                if name not in allowed:
                    raise ValueError(f"Tool not allowed: {name}")
                args = json.loads(call.function.arguments or "{}")
                if name == "run_command":
                    args["confirm"] = confirm
                result = getattr(ws, name)(**args)
            except Exception as e:  # report errors back to the model
                result = f"Error: {e}"
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
    return "Stopped: step limit reached."

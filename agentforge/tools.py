"""Sandboxed workspace tools. Writes are staged and applied only after approval."""
import difflib
import json
import os
import subprocess
import urllib.request
from pathlib import Path

from .retriever import SKIP, search


class Workspace:
    def __init__(self, root="."):
        self.root = Path(root).resolve()
        self.staged: dict[Path, str] = {}

    def _path(self, rel: str) -> Path:
        p = (self.root / rel).resolve()
        if not p.is_relative_to(self.root) or SKIP & set(p.relative_to(self.root).parts):
            raise ValueError(f"Access denied: {rel}")
        return p

    def list_files(self, path="."):
        base = self._path(path)
        files = [str(f.relative_to(self.root)) for f in base.rglob("*")
                 if f.is_file() and not SKIP & set(f.relative_to(self.root).parts)]
        return "\n".join(sorted(files)[:200]) or "(empty)"

    def read_file(self, path):
        p = self._path(path)
        text = self.staged[p] if p in self.staged else p.read_text()
        return text[:20000]

    def search_code(self, query):
        return search(self.root, query)

    def web_search(self, query):
        key = os.getenv("FIRECRAWL_API_KEY")
        if not key:
            return "Web search unavailable: FIRECRAWL_API_KEY is not set."
        req = urllib.request.Request(
            "https://api.firecrawl.dev/v2/search",
            data=json.dumps({"query": query, "limit": 5}).encode(),
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            hits = json.load(r).get("data", {}).get("web", [])
        return "\n\n".join(f"{h.get('title')}\n{h.get('url')}\n{h.get('description', '')}"
                           for h in hits) or "No results."

    def write_file(self, path, content):
        self.staged[self._path(path)] = content
        return f"Staged {path}. It is NOT saved until the user approves."

    def diff(self, p: Path) -> str:
        old = p.read_text() if p.exists() else ""
        name = str(p.relative_to(self.root))
        return "".join(difflib.unified_diff(
            old.splitlines(True), self.staged[p].splitlines(True), f"a/{name}", f"b/{name}"))

    def review(self, approve):
        """approve(diff) -> bool. Returns the number of files written."""
        count = 0
        for p in list(self.staged):
            if approve(self.diff(p)):
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(self.staged[p])
                count += 1
            del self.staged[p]
        return count

    def run_command(self, command, confirm):
        if not confirm(f"Run shell command: {command}"):
            return "User rejected the command."
        r = subprocess.run(command, shell=True, cwd=self.root,
                           capture_output=True, text=True, timeout=60)
        return f"exit={r.returncode}\n{(r.stdout + r.stderr)[-8000:]}"

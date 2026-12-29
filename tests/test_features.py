import asyncio
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock

from agentforge.agent import load_skills, pick_steps
from agentforge.telegram_bot import Bot
from agentforge.tools import Workspace


def test_pick_steps():
    assert pick_steps(["a", "b", "c"], "1,3,9") == ["a", "c"]


def test_skills_and_missing_web_key(tmp_path, monkeypatch):
    (tmp_path / "SKILL.md").write_text("use type hints")
    monkeypatch.setenv("SKILLS_DIRS", str(tmp_path))
    monkeypatch.delenv("FIRECRAWL_API_KEY", raising=False)
    assert "type hints" in load_skills()
    assert "unavailable" in Workspace(tmp_path).web_search("x")


def test_telegram_owner_only_approval(tmp_path):
    ws = Workspace(tmp_path)
    ws.write_file("a.txt", "hi")
    bot = Bot(None, "m", ws, owner=1)
    msg = AsyncMock()
    asyncio.run(bot.send_approval(msg, next(iter(ws.staged))))
    query = AsyncMock(data="y:1")
    asyncio.run(bot.decide(NS(callback_query=query, effective_user=NS(id=2)), None))
    assert not (tmp_path / "a.txt").exists()
    asyncio.run(bot.decide(NS(callback_query=query, effective_user=NS(id=1)), None))
    assert (tmp_path / "a.txt").read_text() == "hi"

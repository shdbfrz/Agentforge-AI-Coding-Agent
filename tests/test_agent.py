from types import SimpleNamespace as NS

import pytest

from agentforge.agent import run
from agentforge.tools import Workspace


def test_sandbox_blocks_escape_and_secrets(tmp_path):
    ws = Workspace(tmp_path)
    for bad in ("../x", ".env"):
        with pytest.raises(ValueError):
            ws.read_file(bad)


def test_writes_need_approval(tmp_path):
    ws = Workspace(tmp_path)
    ws.write_file("a.py", "x = 1\n")
    assert ws.review(lambda d: False) == 0 and not (tmp_path / "a.py").exists()
    ws.write_file("a.py", "x = 1\n")
    assert ws.review(lambda d: True) == 1


def test_search_ranks_relevant_file(tmp_path):
    (tmp_path / "auth.py").write_text("def login_user(password): pass")
    (tmp_path / "math.py").write_text("def add(a, b): return a + b")
    assert Workspace(tmp_path).search_code("user password login").startswith("## auth.py")


def test_read_only_mode_rejects_writes(tmp_path):
    call = NS(id="1", function=NS(name="write_file", arguments='{"path":"a","content":"b"}'))
    replies = iter([NS(tool_calls=[call], model_dump=lambda **k: {"role": "assistant"}),
                    NS(tool_calls=None, content="done")])
    client = NS(chat=NS(completions=NS(
        create=lambda **k: NS(choices=[NS(message=next(replies))]))))
    ws = Workspace(tmp_path)
    assert run(client, "m", "g", ws, lambda t: False, read_only=True) == "done"
    assert not ws.staged

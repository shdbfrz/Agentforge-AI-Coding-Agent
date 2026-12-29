"""Terminal interface: agent, plan and ask modes."""
import argparse

from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
from rich.syntax import Syntax

from .agent import make_client, make_plan, pick_steps, run
from .tools import Workspace

console = Console()


def confirm(text):
    console.print(text, markup=False)
    return input("Approve? [y/N] ").strip().lower() == "y"


def approve(diff):
    console.print(Syntax(diff or "(no changes)", "diff"))
    return input("Apply this change? [y/N] ").strip().lower() == "y"


def run_mode(client, model, ws, mode, goal):
    goals = [goal]
    if mode == "plan":
        steps = make_plan(client, model, goal, ws)
        for i, s in enumerate(steps, 1):
            console.print(f"{i}. {s}", markup=False)
        picked = pick_steps(steps, input("Steps to run (e.g. 1,3 or all): "))
        goals = [f"Overall goal: {goal}\nDo this step: {s}" for s in picked]
    answer = ""
    for g in goals:
        answer = run(client, model, g, ws, confirm, read_only=mode == "ask")
        console.print(Markdown(answer))
    if mode == "ask":
        name = input("Save answer as .md? Filename (Enter to skip): ").strip()
        if name:
            try:
                ws.write_file(name if name.endswith(".md") else name + ".md", answer)
            except ValueError as e:
                console.print(str(e), markup=False)
    if ws.staged:
        console.print(f"Applied {ws.review(approve)} file(s).")


def ask_choice(title, options):
    console.print(title)
    for i, o in enumerate(options, 1):
        console.print(f"  {i}. {o}")
    n = input("> ").strip()
    return options[int(n) - 1] if n.isdigit() and 0 < int(n) <= len(options) else "exit"


def main():
    ap = argparse.ArgumentParser(prog="agentforge")
    ap.add_argument("mode", nargs="?", default="wakeup",
                    choices=["wakeup", "agent", "plan", "ask", "telegram"])
    ap.add_argument("goal", nargs="?")
    ap.add_argument("--dir", default=".", help="workspace directory")
    a = ap.parse_args()
    load_dotenv()
    mode = a.mode
    if mode == "wakeup":
        surface = ask_choice("AgentForge", ["CLI", "Telegram", "exit"])
        if surface == "exit":
            return
        mode = "telegram" if surface == "Telegram" else None
    client, model = make_client()
    ws = Workspace(a.dir)
    if mode == "telegram":
        from .telegram_bot import start
        start(client, model, ws)
    elif mode:
        run_mode(client, model, ws, mode, a.goal or input("Goal: "))
    else:
        while (m := ask_choice("Mode", ["agent", "plan", "ask", "exit"])) != "exit":
            run_mode(client, model, ws, m, input("Goal: "))


if __name__ == "__main__":
    main()

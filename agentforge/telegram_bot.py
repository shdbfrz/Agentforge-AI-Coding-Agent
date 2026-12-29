"""Owner-only Telegram interface with button approval. Shell commands are disabled here."""
import asyncio
import io
import os

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler

from .agent import make_plan, pick_steps, run


class Bot:
    def __init__(self, client, model, ws, owner):
        self.client, self.model, self.ws, self.owner = client, model, ws, owner
        self.steps, self.goal, self.busy, self.pending = [], "", False, {}
        self.counter = 0

    def allowed(self, update):
        return update.effective_user.id == self.owner

    async def command(self, update, context):
        if not self.allowed(update):
            return
        msg = update.effective_message
        cmd = msg.text.split()[0].lstrip("/").split("@")[0]
        text = " ".join(context.args)
        if self.busy or self.pending:
            return await msg.reply_text("Finish the current task and approvals first.")
        if cmd == "start" or not text:
            return await msg.reply_text("/agent goal\n/ask question\n/plan goal, then /run 1,3 or all")
        self.busy = True
        try:
            if cmd == "plan":
                self.goal = text
                self.steps = await asyncio.to_thread(
                    make_plan, self.client, self.model, text, self.ws)
                return await msg.reply_text("\n".join(
                    f"{i}. {s}" for i, s in enumerate(self.steps, 1))[:4000] or "No plan.")
            goals = [text]
            if cmd == "run":
                goals = [f"Overall goal: {self.goal}\nDo this step: {s}"
                         for s in pick_steps(self.steps, text)]
            for goal in goals:
                answer = await asyncio.to_thread(
                    run, self.client, self.model, goal, self.ws,
                    lambda t: False, cmd == "ask")
                await msg.reply_text(answer[:4000] or "Done.")
            for path in self.ws.staged:
                await self.send_approval(msg, path)
        except Exception as e:
            await msg.reply_text(f"Error: {type(e).__name__}")
        finally:
            self.busy = False

    async def send_approval(self, msg, path):
        self.counter += 1
        key = str(self.counter)
        diff = self.ws.diff(path) or "(no changes)"
        buttons = InlineKeyboardMarkup([[
            InlineKeyboardButton("Approve", callback_data=f"y:{key}"),
            InlineKeyboardButton("Reject", callback_data=f"n:{key}")]])
        # Send the whole diff so nothing is approved unseen.
        if len(diff) > 3500:
            await msg.reply_document(io.BytesIO(diff.encode()), filename="change.diff")
            diff = f"Full diff attached for {path.name}."
        await msg.reply_text(diff, reply_markup=buttons)
        self.pending[key] = path

    async def decide(self, update, context):
        query = update.callback_query
        if not self.allowed(update):
            return
        await query.answer()
        choice, key = query.data.split(":")
        path = self.pending.pop(key, None)
        if path is None:
            return
        content = self.ws.staged.pop(path)
        if choice == "y":
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        await query.edit_message_reply_markup(None)
        await query.message.reply_text(f"{'Applied' if choice == 'y' else 'Rejected'}: {path.name}")


def start(client, model, ws):
    token, owner = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_OWNER_ID", "")
    if not token or not owner.isdigit():
        raise SystemExit("Set TELEGRAM_BOT_TOKEN and TELEGRAM_OWNER_ID in .env")
    bot = Bot(client, model, ws, int(owner))
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler(["start", "agent", "ask", "plan", "run"], bot.command))
    app.add_handler(CallbackQueryHandler(bot.decide))
    print("Telegram bot running. Ctrl+C to stop.")
    app.run_polling()

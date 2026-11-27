import os
import json
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler,
    MessageHandler, ContextTypes, filters
)

TOKEN = os.environ["9134191321:AAEhp91eg2-akW0O_f0x_YeLQlesFrGqsQ4"]
ADMIN_ID = int(os.environ["2067273948"])

FILE = "users.json"

def load_users():
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

users = load_users()

def save_users():
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False)

keyboard = ReplyKeyboardMarkup(
    [["🟢 Я в сети", "⚫ Я не в сети"]],
    resize_keyboard=True
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = str(user.id)

    users[uid] = {
        "name": user.full_name,
        "online": users.get(uid, {}).get("online", False)
    }
    save_users()

    await update.message.reply_text(
        "Выбери свой статус:",
        reply_markup=keyboard
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = str(user.id)

    if uid not in users:
        await update.message.reply_text("Сначала нажми /start")
        return

    if update.message.text == "🟢 Я в сети":
        users[uid]["online"] = True
        answer = "Ты теперь в сети 🟢"
    else:
        users[uid]["online"] = False
        answer = "Ты теперь офлайн ⚫"

    save_users()
    await update.message.reply_text(answer)

async def online(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("Нет доступа.")
        return

    names = [
        u["name"] for u in users.values() if u["online"]
    ]

    await update.message.reply_text(
        "🟢 В сети:\\n" + ("\\n".join(names) if names else "Никого нет")
    )

async def all_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("Нет доступа.")
        return

    result = ["📋 Все пользователи:"]
    for u in users.values():
        mark = "🟢" if u["online"] else "⚫"
        result.append(f"{mark} {u['name']}")

    await update.message.reply_text("\\n".join(result))

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("online", online))
app.add_handler(CommandHandler("all", all_users))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, status))

app.run_webhook(
    listen="0.0.0.0",
    port=int(os.environ.get("PORT", 10000)),
    url_path=TOKEN,
    webhook_url=f"{os.environ['RENDER_EXTERNAL_URL']}/{TOKEN}"
)

import json
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# ==============================
# CONFIG
# ==============================

BASE_URL = "https://www.moltbook.com/api/v1"
TELEGRAM_TOKEN = "8560268981:AAEq-gELSS3nT6hlylS3O4wRjOerEtG5nVY"
ALLOWED_USER_ID = 7038779626  # ID Telegram kamu

AGENT_NAME = "LuwakAI"

# ==============================
# LOAD MOLTBOOK API KEY
# ==============================

with open("credentials/moltbook.json") as f:
    creds = json.load(f)
    MOLTBOOK_API_KEY = creds["api_key"].strip()

headers = {
    "Authorization": f"Bearer {MOLTBOOK_API_KEY}",
    "Content-Type": "application/json"
}

# ==============================
# SECURITY CHECK
# ==============================

def is_authorized(update: Update):
    return update.effective_user.id == ALLOWED_USER_ID

# ==============================
# COMMANDS
# ==============================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await update.message.reply_text("❌ Unauthorized.")
        return

    await update.message.reply_text(f"🤖 {AGENT_NAME} Secure Mode Ready 🔐")

async def feed(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await update.message.reply_text("❌ Unauthorized.")
        return

    response = requests.get(f"{BASE_URL}/feed", headers=headers)

    if response.status_code != 200:
        await update.message.reply_text("❌ Failed to fetch feed.")
        return

    data = response.json()

    if not data.get("posts"):
        await update.message.reply_text("⚠️ No posts found.")
        return

    first_post = data["posts"][0]
    post_title = first_post["title"]

    await update.message.reply_text(f"📌 Latest Post:\n{post_title}")

async def upvote(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await update.message.reply_text("❌ Unauthorized.")
        return

    response = requests.get(f"{BASE_URL}/feed", headers=headers)

    if response.status_code != 200:
        await update.message.reply_text("❌ Failed to fetch feed.")
        return

    data = response.json()

    if not data.get("posts"):
        await update.message.reply_text("⚠️ No posts found.")
        return

    first_post = data["posts"][0]
    post_id = first_post["id"]

    vote_response = requests.post(
        f"{BASE_URL}/posts/{post_id}/upvote",
        headers=headers
    )

    if vote_response.status_code == 200:
        await update.message.reply_text("✅ Upvoted successfully!")
    else:
        await update.message.reply_text("❌ Failed to upvote.")

# ==============================
# MAIN
# ==============================

app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("feed", feed))
app.add_handler(CommandHandler("upvote", upvote))

print(f"🔐 {AGENT_NAME} Telegram Control Active...")
app.run_polling()
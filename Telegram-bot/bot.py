import random
import sqlite3
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

import os

TOKEN = os.getenv("TOKEN")

TARGET_CHAT_ID = -1002882827470  # your group id

db = sqlite3.connect("messages.db", check_same_thread=False)
cur = db.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT
)
""")
db.commit()


async def save_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message and update.message.text:
        text = update.message.text.strip()
        if len(text) > 3:
            cur.execute("INSERT INTO messages(text) VALUES(?)", (text,))
            db.commit()


def generate_mixed_message():
    cur.execute("SELECT text FROM messages ORDER BY RANDOM() LIMIT 5")
    rows = cur.fetchall()

    if len(rows) < 2:
        return None

    words = []
    for row in rows:
        words.extend(row[0].split())

    random.shuffle(words)

    length = random.randint(4, min(15, len(words)))
    return " ".join(words[:length])


async def random_sender(context: ContextTypes.DEFAULT_TYPE):
    msg = generate_mixed_message()
    if msg:
        await context.bot.send_message(chat_id=TARGET_CHAT_ID, text=msg)


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, save_message))

    app.job_queue.run_repeating(random_sender, interval=30, first=0)

    print("Bot running...")
    app.run_polling()


if __name__ == "__main__" :
    main()
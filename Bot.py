import os
import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = os.environ["BOT_TOKEN"]

db = sqlite3.connect("social.db", check_same_thread=False)
db.execute("""
CREATE TABLE IF NOT EXISTS profiles (
    user_id INTEGER,
    platform TEXT,
    url TEXT,
    UNIQUE(user_id, platform)
)
""")
db.commit()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎵 TikTok", callback_data="tiktok")],
        [InlineKeyboardButton("📸 Instagram", callback_data="instagram")],
        [InlineKeyboardButton("✈️ Telegram", callback_data="telegram")],
        [InlineKeyboardButton("🔎 Hesapları keşfet", callback_data="discover")]
    ]
    await update.message.reply_text(
        "🚀 SOCIAL GROWTH BOT\n\n"
        "Hoş geldin!\n"
        "Sosyal medya hesabını tanıt ve yeni insanlara ulaş.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data in ("tiktok", "instagram", "telegram"):
        context.user_data["platform"] = query.data
        await query.message.reply_text(
            "Hesabının herkese açık bağlantısını gönder:"
        )

    elif query.data == "discover":
        rows = db.execute(
            "SELECT platform, url FROM profiles LIMIT 20"
        ).fetchall()

        if not rows:
            await query.message.reply_text("Henüz paylaşılmış hesap yok.")
            return

        message = "🔎 PAYLAŞILAN HESAPLAR\n\n"
        for platform, url in rows:
            message += f"• {platform.title()}: {url}\n"

        await query.message.reply_text(message)

async def save_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    platform = context.user_data.get("platform")
    url = update.message.text.strip()

    if not platform:
        await update.message.reply_text("Önce bir platform seç.")
        return

    if not url.startswith(("https://", "http://")):
        await update.message.reply_text("Geçerli bir bağlantı gönder.")
        return

    db.execute(
        """INSERT OR REPLACE INTO profiles
        (user_id, platform, url) VALUES (?, ?, ?)""",
        (update.effective_user.id, platform, url)
    )
    db.commit()

    context.user_data.pop("platform", None)
    await update.message.reply_text(
        "✅ Hesabın başarıyla tanıtım listesine eklendi!"
    )

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, save_profile))
    app.run_polling()

if __name__ == "__main__":
    main()

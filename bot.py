import os
import json
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ["ADMIN_ID"])
USERS_FILE = "users.json"


def load_users() -> set:
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            return set(json.load(f))
    return set()


def save_users(users: set) -> None:
    with open(USERS_FILE, "w") as f:
        json.dump(list(users), f)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    users = load_users()

    if user.id not in users:
        users.add(user.id)
        save_users(users)

        name = user.full_name or "Неизвестный"
        username = f"@{user.username}" if user.username else "нет username"
        msg = (
            f"🆕 Новый пользователь!\n"
            f"Имя: {name}\n"
            f"Username: {username}\n"
            f"ID: {user.id}"
        )
        try:
            await context.bot.send_message(chat_id=ADMIN_ID, text=msg)
        except Exception as e:
            logger.error(f"Не удалось отправить уведомление админу: {e}")

    await update.message.reply_text(
        "Привет! Бот запущен.",
    )


def main() -> None:
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    logger.info("Бот запущен")
    app.run_polling()


if __name__ == "__main__":
    main()

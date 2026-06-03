import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from config import BOT_TOKEN, MAX_TEXT_LENGTH, TEMP_DIR
from tts_service import text_to_speech, delete_file

# Настройка логирования
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# Создаём папку для аудио если её нет
os.makedirs(TEMP_DIR, exist_ok=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    await update.message.reply_text(
        "👋 Привет! Я CloudyTTS — бот для озвучивания текста.\n\n"
        "📝 Просто отправь мне текст, и я озвучу его.\n"
        "🌍 Используй /lang для выбора языка.\n\n"
        f"⚠️ Максимальная длина текста: {MAX_TEXT_LENGTH} символов."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    await update.message.reply_text(
        "📖 Как пользоваться ботом:\n\n"
        "1. Отправь текст — получишь голосовое сообщение\n"
        "2. /lang — выбрать язык озвучки\n"
        "3. /start — начать сначала\n\n"
        "Текущий язык: " + context.user_data.get("lang", "ru")
    )


async def lang_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /lang — показывает кнопки выбора языка"""
    keyboard = [
        [
            InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru"),
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Выбери язык озвучки:", reply_markup=reply_markup)


async def lang_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатия кнопок выбора языка"""
    query = update.callback_query
    await query.answer()

    lang = query.data.split("_")[1]
    context.user_data["lang"] = lang

    lang_names = {"ru": "🇷🇺 Русский", "en": "🇬🇧 English"}
    await query.edit_message_text(f"Язык изменён на: {lang_names[lang]}")


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений — основная логика"""
    text = update.message.text

    # Проверка длины текста
    if len(text) > MAX_TEXT_LENGTH:
        await update.message.reply_text(
            f"❌ Текст слишком длинный!\n"
            f"Максимум {MAX_TEXT_LENGTH} символов, у тебя {len(text)}."
        )
        return

    # Показываем индикатор записи
    await update.message.chat.send_action("record_voice")

    # Получаем выбранный язык (по умолчанию русский)
    lang = context.user_data.get("lang", "ru")

    filepath = None
    try:
        # Синтез речи
        filepath = await text_to_speech(text, lang)

        # Отправляем голосовое сообщение
        with open(filepath, "rb") as audio:
            await update.message.reply_voice(voice=audio)

    except Exception as e:
        logging.error(f"Ошибка синтеза речи: {e}")
        await update.message.reply_text("⚠️ Что-то пошло не так. Попробуй ещё раз.")

    finally:
        # Удаляем временный файл
        if filepath:
            delete_file(filepath)


def main():
    """Запуск бота"""
    app = Application.builder().token(BOT_TOKEN).build()

    # Регистрируем обработчики
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("lang", lang_command))
    app.add_handler(CallbackQueryHandler(lang_callback, pattern="^lang_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("✅ Бот запущен!")
    app.run_polling()


if __name__ == "__main__":
    main()
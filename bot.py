import logging
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters
)

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Константы для состояний разговора
CHOOSING, PRESENTATION_TYPE, VIDEO_TYPE, PAYMENT_PROOF, COLLECT_INFO = range(5)

# ID администратора (замените на ваш Telegram ID)
ADMIN_ID = 6319259668  # ЗАМЕНИТЕ НА ВАШ ID

# Платежные реквизиты
PAYMENT_INFO = """💳 Оплата:
Карта: 4021 8300 3293 4652
M Банк: +996 772 123 369
USDT (TRC-20): TRjdnssBBDy17kC9EuASzVZkxDpNSNaxKE

После оплаты нажмите кнопку «Я оплатил»."""

# Пример заполнения для презентации
PRESENTATION_FORM = """📝 Отправьте фото чека и заполните форму ниже: (выше пример)

-------------------------------------------
Презентация по дисциплине:
На тему:

Выполнил студент(ка):
Группа:
Проверил(а):
WhatsApp:

Комментарий:"""

# Пример заполнения для видео
VIDEO_FORM = """📝 Отправьте фото чека и заполните:

Комментарий:
WhatsApp:"""


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обработчик команды /start"""
    keyboard = [
        [KeyboardButton("📊 Презентация")],
        [KeyboardButton("🎥 Видео")]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

    await update.message.reply_text(
        "👋 Привет!\n"
        "Я — бот, который продаёт готовые презентации и видео с озвучкой для студентов "
        "Кыргызского авиационного института им. И. Абдраимова.\n"
        "Выбери, что хочешь приобрести:",
        reply_markup=reply_markup
    )

    return CHOOSING


async def choose_presentation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Выбор типа презентации"""
    keyboard = [
        [KeyboardButton("Простая (139 сом)")],
        [KeyboardButton("Сложная (189 сом)")],
        [KeyboardButton("⬅️ Назад")]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

    await update.message.reply_text(
        "Выбери качество презентации:\n\n"
        "🔹 Простая — 139 сом.\n"
        "Подходит для обычной сдачи, меньше эффектов и минимальный дизайн.\n\n"
        "🔹 Сложная — 189 сом.\n"
        "Более качественный дизайн, анимации, стильное оформление.",
        reply_markup=reply_markup
    )

    context.user_data['product_type'] = 'presentation'
    return PRESENTATION_TYPE


async def choose_video(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Выбор типа видео"""
    keyboard = [
        [KeyboardButton("Простое (449 сом)")],
        [KeyboardButton("Сложное (589 сом)")],
        [KeyboardButton("⬅️ Назад")]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

    await update.message.reply_text(
        "Выбери качество видео:\n\n"
        "🔹 Простое — 449 сом.\n"
        "Базовая озвучка, минимальные эффекты.\n\n"
        "🔹 Сложное — 589 сом.\n"
        "Улучшенная озвучка, эффекты, визуальный монтаж.",
        reply_markup=reply_markup
    )

    context.user_data['product_type'] = 'video'
    return VIDEO_TYPE


async def presentation_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обработка выбора типа презентации"""
    choice = update.message.text

    if "Простая" in choice:
        context.user_data['presentation_type'] = 'Простая'
        context.user_data['price'] = 139
    elif "Сложная" in choice:
        context.user_data['presentation_type'] = 'Сложная'
        context.user_data['price'] = 189
    else:
        return await start(update, context)

    keyboard = [
        [KeyboardButton("✔️ Я оплатил")],
        [KeyboardButton("⬅️ Назад")]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

    await update.message.reply_text(PAYMENT_INFO, reply_markup=reply_markup)

    return PAYMENT_PROOF


async def video_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обработка выбора типа видео"""
    choice = update.message.text

    if "Простое" in choice:
        context.user_data['video_type'] = 'Простое'
        context.user_data['price'] = 449
    elif "Сложное" in choice:
        context.user_data['video_type'] = 'Сложное'
        context.user_data['price'] = 589
    else:
        return await start(update, context)

    keyboard = [
        [KeyboardButton("✔️ Я оплатил")],
        [KeyboardButton("⬅️ Назад")]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

    await update.message.reply_text(PAYMENT_INFO, reply_markup=reply_markup)

    return PAYMENT_PROOF


async def payment_confirmed(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Подтверждение оплаты"""
    if context.user_data['product_type'] == 'presentation':
        form_text = PRESENTATION_FORM
        # URL примера оформления для презентации (ЗАМЕНИТЕ на ваше фото)
        example_photo_url = "https://via.placeholder.com/800x600.png?text=Пример+оформления+для+презентации"
    else:
        form_text = VIDEO_FORM
        # URL примера оформления для видео (ЗАМЕНИТЕ на ваше фото)
        example_photo_url = "https://via.placeholder.com/800x600.png?text=Пример+оформления+для+видео"

    # Отправляем фото с примером + текст
    # В функции payment_confirmed замените:
    await update.message.reply_photo(
        photo=open('photo_2025-12-04_20-03-46.jpg', 'rb'),  # путь к файлу
        caption=form_text,
        reply_markup=ReplyKeyboardRemove()
    )
    return COLLECT_INFO


async def collect_order_info(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Сбор информации о заказе (фото чека + текст)"""
    user = update.effective_user

    # Сохраняем фото чека, если есть
    if update.message.photo:
        context.user_data['receipt_photo'] = update.message.photo[-1].file_id
        await update.message.reply_text(
            "Фото чека получено! Теперь отправьте заполненную форму текстом."
        )
        return COLLECT_INFO

    # Сохраняем текст с данными
    if update.message.text:
        context.user_data['order_details'] = update.message.text

        # Отправка подтверждения пользователю
        keyboard = [
            [KeyboardButton("📊 Презентация")],
            [KeyboardButton("🎥 Видео")]
        ]
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

        await update.message.reply_text(
            "Спасибо! 🙌\n"
            "Я принял ваш запрос.\n"
            "Пожалуйста ожидайте от 1 часа до 1 дня — работа будет отправлена в WhatsApp.",
            reply_markup=reply_markup
        )

        # Отправка информации админу
        product_type = context.user_data.get('product_type')
        price = context.user_data.get('price')

        if product_type == 'presentation':
            product_name = f"Презентация ({context.user_data.get('presentation_type')})"
        else:
            product_name = f"Видео ({context.user_data.get('video_type')})"

        admin_message = (
            f"🔔 НОВЫЙ ЗАКАЗ!\n\n"
            f"👤 Пользователь: {user.first_name} {user.last_name or ''}\n"
            f"🆔 Username: @{user.username or 'отсутствует'}\n"
            f"🆔 Telegram ID: {user.id}\n\n"
            f"🛒 Товар: {product_name}\n"
            f"💰 Цена: {price} сом\n\n"
            f"📋 Детали заказа:\n{context.user_data.get('order_details')}"
        )

        try:
            # Отправляем фото чека админу
            if 'receipt_photo' in context.user_data:
                await context.bot.send_photo(
                    chat_id=ADMIN_ID,
                    photo=context.user_data['receipt_photo'],
                    caption=admin_message
                )
            else:
                await context.bot.send_message(
                    chat_id=ADMIN_ID,
                    text=admin_message
                )
        except Exception as e:
            logging.error(f"Ошибка отправки админу: {e}")

        # Очищаем данные пользователя
        context.user_data.clear()

        return CHOOSING

    return COLLECT_INFO


async def back_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обработка кнопки Назад"""
    return await start(update, context)


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Отмена и выход из разговора"""
    await update.message.reply_text(
        "До свидания! Для повторного запуска используйте /start",
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END


def main() -> None:
    """Запуск бота"""
    # ЗАМЕНИТЕ 'YOUR_BOT_TOKEN' на токен вашего бота
    application = Application.builder().token("8571498780:AAEPKrSOwq2O1RDoJQ51kHtJdwGI_LO2w8U").build()

    # Определяем обработчик разговора
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CHOOSING: [
                MessageHandler(filters.Regex("^📊 Презентация$"), choose_presentation),
                MessageHandler(filters.Regex("^🎥 Видео$"), choose_video),
            ],
            PRESENTATION_TYPE: [
                MessageHandler(filters.Regex("^Простая|Сложная"), presentation_selected),
                MessageHandler(filters.Regex("^⬅️ Назад$"), back_button),
            ],
            VIDEO_TYPE: [
                MessageHandler(filters.Regex("^Простое|Сложное"), video_selected),
                MessageHandler(filters.Regex("^⬅️ Назад$"), back_button),
            ],
            PAYMENT_PROOF: [
                MessageHandler(filters.Regex("^✔️ Я оплатил$"), payment_confirmed),
                MessageHandler(filters.Regex("^⬅️ Назад$"), back_button),
            ],
            COLLECT_INFO: [
                MessageHandler(filters.PHOTO | filters.TEXT & ~filters.COMMAND, collect_order_info),
            ],
        },
        fallbacks=[
            CommandHandler("cancel", cancel),
            CommandHandler("start", start),
        ],

    )

    application.add_handler(conv_handler)

    # Запуск бота
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
#!/bin/python3

import logging
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext

# Настройка логирования
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Словарь для хранения данных пользователей
users = {}

# Функция для старта бота
def start(update: Update, context: CallbackContext) -> None:
    reply_keyboard = [['Клиент', 'Водитель']]
    update.message.reply_text(
        "Привет, ты зашел в НеТакс, если ты клиент, здесь можешь вызвать себе такси за ту стоимость, которую укажешь. "
        "Этот бот для клиентов и водителей. Оплата происходит напрямую с водителем без посредников. "
        "Для водителя также есть вкусные привилегии, никаких комиссий и удержаний. "
        "А теперь скажи, ты клиент или водитель?",
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True)
    )

# Функция обработки выбора клиента или водителя
def handle_role_selection(update: Update, context: CallbackContext) -> None:
    user_id = update.message.from_user.id
    role = update.message.text

    if role == "Клиент":
        users[user_id] = {"role": "client"}
        context.bot.send_message(chat_id=user_id, text="Укажите ваше Имя:")
    elif role == "Водитель":
        users[user_id] = {"role": "driver"}
        context.bot.send_message(chat_id=user_id, text="Укажите ваше Имя:")

# Функция обработки текстовых сообщений
def handle_message(update: Update, context: CallbackContext) -> None:
    user_id = update.message.from_user.id

    if user_id not in users:
        return

    user_data = users[user_id]

    if user_data["role"] == "client":
        handle_client_registration(update, context)
    elif user_data["role"] == "driver":
        handle_driver_registration(update, context)

# Обработка регистрации клиента
def handle_client_registration(update: Update, context: CallbackContext) -> None:
    user_data = users[update.message.from_user.id]

    if "name" not in user_data:
        user_data["name"] = update.message.text
        context.bot.send_message(chat_id=update.message.from_user.id, text="Укажите ваш номер:")
    elif "phone" not in user_data:
        user_data["phone"] = update.message.text
        # Записать id аккаунта в файл (реализуйте по своему усмотрению)
        with open('clients.txt', 'a') as f:
            f.write(f"{update.message.from_user.id},{user_data['name']},{user_data['phone']}\n")
        context.bot.send_message(chat_id=update.message.from_user.id, text="Теперь вы можете заказать машину. Отправьте вашу геопозицию.")

# Обработка регистрации водителя
def handle_driver_registration(update: Update, context: CallbackContext) -> None:
    user_data = users[update.message.from_user.id]

    if "name" not in user_data:
        user_data["name"] = update.message.text
        context.bot.send_message(chat_id=update.message.from_user.id, text="Укажите ваш номер:")
    elif "phone" not in user_data:
        user_data["phone"] = update.message.text
        context.bot.send_message(chat_id=update.message.from_user.id, text="Номер машины:")
    elif "car_number" not in user_data:
        user_data["car_number"] = update.message.text
        context.bot.send_message(chat_id=update.message.from_user.id, text="Марка и цвет машины:")
    elif "car_info" not in user_data:
        user_data["car_info"] = update.message.text
        context.bot.send_message(chat_id=update.message.from_user.id, text="Сделайте селфи и пришлите его:")
    elif "selfie" not in user_data:
        user_data["selfie"] = update.message.photo[-1].file_id  # Сохраняем фото
        # Записать id аккаунта в файл (реализуйте по своему усмотрению)
        with open('drivers.txt', 'a') as f:
            f.write(f"{update.message.from_user.id},{user_data['name']},{user_data['phone']},{user_data['car_number']},{user_data['car_info']}\n")
        context.bot.send_message(chat_id=update.message.from_user.id, text="Вы зарегистрированы как водитель. Ожидайте вызовов.")

def main() -> None:
    # Создаем объект Updater и передаем ему токен вашего бота
    updater = Updater("YOUR_BOT_TOKEN")

    # Получаем диспетчер для регистрации обработчиков
    dispatcher = updater.dispatcher

    # Регистрация обработчиков команд и сообщений
    dispatcher.add_handler(CommandHandler("start", start))
    dispatcher.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_role_selection))
    dispatcher.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_message))

    # Запускаем бота
    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()


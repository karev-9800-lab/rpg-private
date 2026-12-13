#!/bin/python3

from aiogram import Bot, Dispatcher, types
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils import executor
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import os

API_TOKEN = '8156962835:AAFx1iuy0UM3JOagXKTIkeFLksdAdhksKt0'

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot, storage=MemoryStorage())

clients = []
drivers = []

# States
class ClientRegistration(StatesGroup):
    name = State()
    phone = State()
    waiting_location = State()
    destination = State()
    price = State()

class DriverRegistration(StatesGroup):
    name = State()
    phone = State()
    car_number = State()
    car_info = State()
    selfie = State()

# Keyboards
start_kb = ReplyKeyboardMarkup(resize_keyboard=True).add("Клиент", "Водитель")
skip_price_kb = ReplyKeyboardMarkup(resize_keyboard=True).add("Пропустить")

# START
@dp.message_handler(commands=['start'])
async def start_handler(message: types.Message):
    await message.answer(
        "Привет, ты зашел в НеТакс, если ты клиент, здесь можешь вызвать себе такси за ту стоимость, которую укажешь. "
        "Этот бот для клиентов и водителей. Оплата происходит напрямую с водителем без посредников. "
        "Для водителя также есть вкусные привилегии, никаких комиссий и удержаний.\n"
        "А теперь скажи, ты клиент или водитель?",
        reply_markup=start_kb
    )

# РЕГИСТРАЦИЯ КЛИЕНТА
@dp.message_handler(lambda msg: msg.text == "Клиент")
async def client_start(message: types.Message):
    await message.answer("Укажите ваше Имя:")
    await ClientRegistration.name.set()

@dp.message_handler(state=ClientRegistration.name)
async def client_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Укажите ваш номер:")
    await ClientRegistration.next()


# Кнопки: выбор между геопозицией и адресом
location_or_address_kb = ReplyKeyboardMarkup(resize_keyboard=True).add(
    KeyboardButton("📍 Отправить геопозицию", request_location=True),
    KeyboardButton("📝 Ввести адрес вручную")
)

@dp.message_handler(state=ClientRegistration.phone)
async def client_phone(message: types.Message, state: FSMContext):
    await state.update_data(phone=message.text)
    with open("data/clients.txt", "a") as f:
        f.write(f"{message.from_user.id}\n")
    await message.answer(
        "Теперь вы можете заказать машину.\n"
        "📍 Отправьте геопозицию или 📝 введите адрес вручную.",
        reply_markup=location_or_address_kb
    )
    await ClientRegistration.waiting_location.set()

@dp.message_handler(content_types=types.ContentType.LOCATION, state=ClientRegistration.waiting_location)
async def client_location(message: types.Message, state: FSMContext):
    await state.update_data(location=f"{message.location.latitude}, {message.location.longitude}")
    await message.answer("Куда едем?", reply_markup=types.ReplyKeyboardRemove())
    await ClientRegistration.next()

@dp.message_handler(lambda msg: msg.text.startswith("📝") or True, state=ClientRegistration.waiting_location)
async def client_location_text(message: types.Message, state: FSMContext):
    if message.text.startswith("📝"):
        await message.answer("Пожалуйста, введите адрес, откуда вас забрать:", reply_markup=types.ReplyKeyboardRemove())
        return
    await state.update_data(location=message.text)
    await message.answer("Куда едем?")
    await ClientRegistration.next()


@dp.message_handler(content_types=types.ContentType.LOCATION, state=ClientRegistration.waiting_location)
async def client_location(message: types.Message, state: FSMContext):
    await state.update_data(location=message.location)
    await message.answer("Куда едем?")
    await ClientRegistration.next()

@dp.message_handler(state=ClientRegistration.destination)
async def client_destination(message: types.Message, state: FSMContext):
    await state.update_data(destination=message.text)
    await message.answer("Укажи предпочтительную цену:", reply_markup=skip_price_kb)
    await ClientRegistration.next()

@dp.message_handler(state=ClientRegistration.price)
async def client_price(message: types.Message, state: FSMContext):
    data = await state.get_data()
    price = message.text if message.text != "Пропустить" else "Не указана"
    request_data = {
        'Имя клиента': data['name'],
        'Телефон': data['phone'],
        'Координаты': f"{data['location'].latitude}, {data['location'].longitude}",
        'Адрес назначения': data['destination'],
        'Предпочтительная цена': price,
        'Client_id': message.from_user.id
    }
    # Передача водителям
    await send_to_drivers(request_data)
    await message.answer("Ваш запрос отправлен водителям. Ожидайте отклик.")
    await state.finish()

async def send_to_drivers(request_data):
    with open("data/drivers.txt") as f:
        driver_ids = f.read().splitlines()
    for did in driver_ids:
        try:
            kb = ReplyKeyboardMarkup(resize_keyboard=True).add("Беру заказ", "Указать свою цену")
            text = (
                f"🚕 Новый заказ:\n"
                f"📍 Откуда: {request_data['Координаты']}\n"
                f"🏁 Куда: {request_data['Адрес назначения']}\n"
                f"💰 Цена: {request_data['Предпочтительная цена']}"
            )
            await bot.send_message(chat_id=int(did), text=text, reply_markup=kb)
        except Exception as e:
            print(f"Не удалось отправить водителю {did}: {e}")

# РЕГИСТРАЦИЯ ВОДИТЕЛЯ
@dp.message_handler(lambda msg: msg.text == "Водитель")
async def driver_start(message: types.Message):
    await message.answer("Укажите ваше Имя:")
    await DriverRegistration.name.set()

@dp.message_handler(state=DriverRegistration.name)
async def driver_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Укажите ваш номер:")
    await DriverRegistration.next()

@dp.message_handler(state=DriverRegistration.phone)
async def driver_phone(message: types.Message, state: FSMContext):
    await state.update_data(phone=message.text)
    await message.answer("Номер машины:")
    await DriverRegistration.next()

@dp.message_handler(state=DriverRegistration.car_number)
async def driver_car_number(message: types.Message, state: FSMContext):
    await state.update_data(car_number=message.text)
    await message.answer("Марка и цвет машины:")
    await DriverRegistration.next()

@dp.message_handler(state=DriverRegistration.car_info)
async def driver_car_info(message: types.Message, state: FSMContext):
    await state.update_data(car_info=message.text)
    await message.answer("Сделайте селфи и пришлите его:")
    await DriverRegistration.next()

@dp.message_handler(content_types=types.ContentType.PHOTO, state=DriverRegistration.selfie)
async def driver_selfie(message: types.Message, state: FSMContext):
    await state.update_data(photo=message.photo[-1].file_id)
    with open("data/drivers.txt", "a") as f:
        f.write(f"{message.from_user.id}\n")
    await message.answer("Вы зарегистрированы как водитель. Ожидайте заказы.")
    await state.finish()

if __name__ == '__main__':
    os.makedirs("data", exist_ok=True)
    executor.start_polling(dp, skip_updates=True)


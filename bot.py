import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from aiogram.fsm.storage.memory import MemoryStorage

# === ТВОЙ ТОКЕН (ЗАМЕНИ НА СВОЙ!) ===
BOT_TOKEN = "8056615752:AAFhWtJyG-YsJ03Te27zSnO9YNkO51cRHdE"  
ADMIN_ID = 1471698415

# === НАСТРОЙКА ЛОГИРОВАНИЯ ===
logging.basicConfig(level=logging.INFO)

# === СОЗДАЕМ БОТА ===
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# === СОСТОЯНИЯ ===
class Form(StatesGroup):
    name = State()
    phone = State()
    question = State()

# === КОМАНДА /start ===
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    kb = [
        [types.KeyboardButton(text="📝 Оставить заявку")],
        [types.KeyboardButton(text="ℹ️ О нас")]
    ]
    keyboard = types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)
    
    await message.answer(
        "👋 Привет! Я бот для сбора заявок.\n\n"
        "Нажми «📝 Оставить заявку», чтобы мы могли с тобой связаться.",
        reply_markup=keyboard
    )

# === КНОПКА "О нас" ===
@dp.message(F.text == "ℹ️ О нас")
async def about(message: types.Message):
    await message.answer(
        "📌 Этот бот создан для портфолио.\n\n"
        "Он собирает заявки и отправляет их администратору.\n\n"
        "Хочешь такого же бота? Напиши мне!"
    )

# === НАЧАЛО ЗАЯВКИ ===
@dp.message(F.text == "📝 Оставить заявку")
async def get_name(message: types.Message, state: FSMContext):
    await state.set_state(Form.name)
    await message.answer(
        "Как тебя зовут?",
        reply_markup=types.ReplyKeyboardRemove()
    )

# === ПОЛУЧАЕМ ИМЯ ===
@dp.message(Form.name)
async def get_phone(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Form.phone)
    await message.answer("📞 Какой у тебя телефон? Мы перезвоним в ближайшее время.")

# === ПОЛУЧАЕМ ТЕЛЕФОН ===
@dp.message(Form.phone)
async def get_question(message: types.Message, state: FSMContext):
    await state.update_data(phone=message.text)
    await state.set_state(Form.question)
    await message.answer("❓ Есть ли вопросы? (можно написать 'нет')")

# === ПОЛУЧАЕМ ВОПРОС И ОТПРАВЛЯЕМ ЗАЯВКУ ===
@dp.message(Form.question)
async def send_to_admin(message: types.Message, state: FSMContext):
    await state.update_data(question=message.text)
    data = await state.get_data()
    
    admin_message = (
        f"📬 **Новая заявка!**\n\n"
        f"👤 **Имя:** {data['name']}\n"
        f"📞 **Телефон:** {data['phone']}\n"
        f"❓ **Вопрос:** {data['question']}"
    )
    
    await bot.send_message(ADMIN_ID, admin_message, parse_mode="Markdown")
    
    await message.answer(
        "✅ **Спасибо! Твоя заявка принята.**\n\n"
        "Мы свяжемся с тобой в ближайшее время.",
        parse_mode="Markdown"
    )
    
    kb = [
        [types.KeyboardButton(text="📝 Оставить заявку")],
        [types.KeyboardButton(text="ℹ️ О нас")]
    ]
    keyboard = types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)
    await message.answer("Что хочешь сделать дальше?", reply_markup=keyboard)
    
    await state.clear()

# === ЗАПУСК ===
async def main():
    print("🚀 Бот запускается...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
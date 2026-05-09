import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton,
    CallbackQuery
)
from lessons_data import get_lesson, get_total_lessons

BOT_TOKEN = "8577980842:AAHUmsr79dLRmmCxz93VeHM4rj1f3OrKAz8"
ADMIN_ID = 123456789  # замените на свой Telegram ID

logging.basicConfig(level=logging.INFO)
storage = MemoryStorage()
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=storage)

class FeedbackStates(StatesGroup):
    waiting_for_feedback = State()

def get_main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="▶ Начать курс")],
            [KeyboardButton(text="📚 Список уроков")],
            [KeyboardButton(text="🏠 Главное меню")],
            [KeyboardButton(text="📩 Обратная связь")]
        ],
        resize_keyboard=True
    )

def get_lessons_menu() -> InlineKeyboardMarkup:
    total = get_total_lessons()
    kb = InlineKeyboardMarkup(inline_keyboard=[])
    row = []
    for i in range(total):
        row.append(InlineKeyboardButton(text=str(i), callback_data=f"lesson_{i}"))
        if len(row) == 10:
            kb.inline_keyboard.append(row)
            row = []
    if row:
        kb.inline_keyboard.append(row)
    return kb

def get_nav_keyboard(current_lesson_id: int) -> InlineKeyboardMarkup:
    total = get_total_lessons()
    buttons = []
    if current_lesson_id > 0:
        buttons.append(InlineKeyboardButton(text="◀ Предыдущий", callback_data=f"lesson_{current_lesson_id-1}"))
    buttons.append(InlineKeyboardButton(text="📚 Список уроков", callback_data="menu"))
    if current_lesson_id < total - 1:
        buttons.append(InlineKeyboardButton(text="Следующий ▶", callback_data=f"lesson_{current_lesson_id+1}"))
    return InlineKeyboardMarkup(inline_keyboard=[buttons])

async def edit_or_send(message: types.Message, text: str, reply_markup=None, state: FSMContext = None):
    if state:
        data = await state.get_data()
        last_msg_id = data.get("last_bot_msg_id")
        if last_msg_id:
            try:
                await bot.edit_message_text(text, chat_id=message.chat.id, message_id=last_msg_id,
                                           parse_mode="HTML", reply_markup=reply_markup)
                return
            except:
                pass
    sent = await message.answer(text, parse_mode="HTML", reply_markup=reply_markup)
    if state:
        await state.update_data(last_bot_msg_id=sent.message_id)

async def show_main_menu(message: types.Message, state: FSMContext):
    text = (
        "👋 Добро пожаловать в курс HTML (Beginner → Junior Base)!\n\n"
        "📖 Здесь вы изучите HTML с нуля.\n"
        "Курс состоит из 42 уроков (0 – подготовка, 1..41 – полный курс).\n\n"
        "Используйте кнопки:\n"
        "• ▶ Начать курс – начать с урока 0\n"
        "• 📚 Список уроков – выбрать любой урок\n\n"
        "👇 Начните с первого урока:"
    )
    await edit_or_send(message, text, get_main_keyboard(), state)

async def show_lesson(event, lesson_id: int, state: FSMContext):
    lesson = get_lesson(lesson_id)
    if not lesson:
        await event.answer("❌ Урок не найден.")
        return
    text = f"<b>Урок {lesson_id}</b>\n\n<b>{lesson['title']}</b>\n\n{lesson['content']}"
    total = get_total_lessons()
    text += f"\n\n<b>📌 Урок {lesson_id} из {total-1}</b>"
    if isinstance(event, types.CallbackQuery):
        await event.message.edit_text(text, parse_mode="HTML", reply_markup=get_nav_keyboard(lesson_id))
        await event.answer()
    else:
        await edit_or_send(event, text, get_nav_keyboard(lesson_id), state)

@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    await show_main_menu(message, state)

@dp.message(F.text == "▶ Начать курс")
async def handle_start_course(message: types.Message, state: FSMContext):
    await state.update_data(last_bot_msg_id=None)
    await show_lesson(message, 0, state)

@dp.message(F.text == "📚 Список уроков")
async def handle_lessons_list(message: types.Message, state: FSMContext):
    await edit_or_send(message, "📚 <b>Выберите номер урока</b>", get_lessons_menu(), state)

@dp.message(F.text == "🏠 Главное меню")
async def handle_main_menu(message: types.Message, state: FSMContext):
    await show_main_menu(message, state)

@dp.message(F.text == "📩 Обратная связь")
async def handle_feedback(message: types.Message, state: FSMContext):
    await state.set_state(FeedbackStates.waiting_for_feedback)
    sent = await message.answer("📨 Напишите ваше сообщение для обратной связи. Отменить – /cancel")
    await state.update_data(feedback_msg_id=sent.message_id)

@dp.message(Command("cancel"))
async def cancel_feedback(message: types.Message, state: FSMContext):
    if await state.get_state() == FeedbackStates.waiting_for_feedback:
        data = await state.get_data()
        if 'feedback_msg_id' in data:
            try:
                await bot.delete_message(message.chat.id, data['feedback_msg_id'])
            except:
                pass
        await state.clear()
        await edit_or_send(message, "❌ Отправка отменена.", get_main_keyboard(), state)
    else:
        await edit_or_send(message, "Нет активного действия.", get_main_keyboard(), state)

@dp.message(StateFilter(FeedbackStates.waiting_for_feedback))
async def receive_feedback(message: types.Message, state: FSMContext):
    feedback_text = message.text
    user = message.from_user
    user_info = f"👤 {user.full_name} (@{user.username}) [ID: {user.id}]"
    full_message = f"📬 <b>Обратная связь</b>\n{user_info}\n\n<b>Сообщение:</b>\n{feedback_text}"
    if ADMIN_ID and ADMIN_ID != 123456789:
        try:
            await bot.send_message(ADMIN_ID, full_message, parse_mode="HTML")
            reply_text = "✅ Спасибо! Ваше сообщение отправлено администратору."
        except:
            reply_text = "⚠️ Не удалось отправить сообщение администратору."
    else:
        reply_text = "ℹ️ Обратная связь временно недоступна (не указан ADMIN_ID)."
    data = await state.get_data()
    if 'feedback_msg_id' in data:
        try:
            await bot.delete_message(message.chat.id, data['feedback_msg_id'])
        except:
            pass
    try:
        await message.delete()
    except:
        pass
    await state.clear()
    sent = await message.answer(reply_text, reply_markup=get_main_keyboard())
    await asyncio.sleep(3)
    try:
        await sent.delete()
    except:
        pass
    await show_main_menu(message, state)

@dp.callback_query()
async def inline_handler(callback: CallbackQuery, state: FSMContext):
    data = callback.data
    if data == "menu":
        await callback.message.edit_text("📚 <b>Выберите номер урока</b>", parse_mode="HTML", reply_markup=get_lessons_menu())
        await callback.answer()
    elif data.startswith("lesson_"):
        lesson_id = int(data.split("_")[1])
        await show_lesson(callback, lesson_id, state)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
import asyncio
import logging
import os
import random
import sys
import sqlite3

from aiogram import Bot, Dispatcher, F
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.exceptions import TelegramConflictError, TelegramUnauthorizedError
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
)

TOKEN = "8614202413:AAFBcOyHmK5QhCIc67EBC_QvaQPev3GVxI0"

if not TOKEN:
    print(
        "❌ Переменная окружения BOT_TOKEN не задана.\n\n"
        "Как задать:\n"
        "  Windows (PowerShell):  $env:BOT_TOKEN=\"8979531511:AAG_TK0OLkwiMlGkjrc0pBkEhwsnrOBDcHwn"
        "  Windows (cmd):         set BOT_TOKEN=8979531511:AAG_TK0OLkwiMlGkjrc0pBkEhwsnrOBDcHw"
        "  macOS / Linux:         export BOT_TOKEN=\"8979531511:AAG_TK0OLkwiMlGkjrc0pBkEhwsnrOBDcHw"
        "  PyCharm:               Run → Edit Configurations → Environment variables\n"
    )
    sys.exit(1)


bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML),
)
dp = Dispatcher(storage=MemoryStorage())


class GameState(StatesGroup):
    playing = State()


@dp.message(Command("start"))
async def start_command(message: Message):
    await message.answer(
        "👋 Привет!\n\n"
        "Напиши /game, чтобы сыграть в «Угадай число»."
    )


@dp.message(Command("game"))
async def game_command(message: Message, state: FSMContext):
    await state.clear()

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🟢 Лёгкий (1–10)",
                    callback_data="level:10"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🟡 Средний (1–100)",
                    callback_data="level:100"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🔴 Сложный (1–1000)",
                    callback_data="level:1000"
                )
            ],
        ]
    )
    await message.answer("Выбери уровень сложности:", reply_markup=keyboard)


def init_db():
    conn = sqlite3.connect("project.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            count INTEGER NOT NULL
        )
    ''')
    conn.commit()
    conn.close()
    print("Database initialized successfully.")


def add_item(name: str, count: int):
    conn = sqlite3.connect("project.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO items (name, count) VALUES (?, ?)", (name, count))
    conn.commit()
    conn.close()


def get_all_items():
    conn = sqlite3.connect("project.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name, count FROM items ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return rows


def update_item_count(item_id: int, new_count: int):    
    conn = sqlite3.connect("project.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE items SET count = ? WHERE id = ?", (new_count, item_id))
    conn.commit()
    conn.close()


def delete_item(item_id: int):
    conn = sqlite3.connect("project.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()


@dp.callback_query(F.data.startswith("level:"))
async def choose_level(callback: CallbackQuery, state: FSMContext):
    max_number = int(callback.data.split(":")[1])

    secret_number = random.randint(1, max_number)

    await state.set_state(GameState.playing)

    await state.update_data(
        secret_number=secret_number,
        max_number=max_number,
        attempts=0,
    )

    await callback.message.edit_text(
        f"🎯 <b>Число загадано!</b>\n\n"
        f"Диапазон: <b>1–{max_number}</b>\n\n"
        f"Отправь свою догадку числом."
    )

    await callback.answer()


@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "ℹ️ <b>Помощь</b>\n\n"
        "Напиши /game, чтобы сыграть в «Угадай число».\n"
        "Выбери уровень сложности и отправь свою догадку числом.\n"
        "Бот подскажет, больше или меньше загаданное число.\n\n"
        "Чтобы посмотреть таблицу лидеров, напиши /lead.\n"
        "Чтобы посмотреть зал славы, напиши /fame."
    )


@dp.message(GameState.playing)
async def guess_number(message: Message, state: FSMContext):
    if not message.text:
        await message.answer("❌ Отправь число.")
        return

    text = message.text.strip()

    try:
        guess = int(text)
    except ValueError:
        await message.answer(
            "❌ Нужно отправить целое число.\n"
            "Например: <code>42</code>"
        )
        return

    data = await state.get_data()

    secret_number = data["secret_number"]
    max_number = data["max_number"]
    attempts = data["attempts"]

    if guess < 1 or guess > max_number:
        await message.answer(
            f"❌ Число должно быть от <b>1</b> до <b>{max_number}</b>."
        )
        return

    attempts += 1

    await state.update_data(attempts=attempts)

    if guess < secret_number:
        await message.answer("⬆️ Моё число <b>больше</b>!")

    elif guess > secret_number:
        await message.answer("⬇️ Моё число <b>меньше</b>!")

    else:
        await message.answer(
            f"🎉 <b>Ты угадал!</b>\n\n"
            f"Загаданное число: <b>{secret_number}</b>\n"
            f"Попыток: <b>{attempts}</b>\n\n"
            f"🎮 Чтобы сыграть ещё раз, напиши /game"
        )

        await state.clear()


@dp.message(Command("add"))
async def add_command(message: Message):
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        await message.answer("Использование: /add <название> <количество>")
        return
    name = parts[1]
    try:
        count = int(parts[2])
    except ValueError:
        await message.answer("Количество должно быть целым числом.")
        return

    add_item(name, count)
    await message.answer(f"Добавлено: {name} (количество: {count})")


@dp.message(Command("list"))
async def list_command(message: Message):
    items = get_all_items()
    if not items:
        await message.answer("Список пуст.")
        return

    text_msg = "Список предметов:\n"
    for name, count in items:
        text_msg += f"- {name}: {count}\n"
    await message.answer(text_msg)


@dp.message(Command("about"))
async def about(message: Message):
    await message.answer("Это бот с играми и базой данных.")


@dp.message(Command("lead"))
async def leaderboard(message: Message):
    await message.answer("Таблица лидеров пока пуста.")


@dp.message(Command("fame"))
async def hall_fame_com(message: Message):
    await message.answer("Зал славы пока пуст.")


@dp.message()
async def fallback(message: Message):
    await message.answer("Не понял 🤔 Напиши /game, чтобы начать игру.")


async def main():
    init_db()
    try:
        me = await bot.get_me()
    except TelegramUnauthorizedError:
        print("❌ Токен неверный или отозван. Проверь его у @BotFather.")
        return

    print(f"✅ Бот запущен: @{me.username} (id={me.id})")
    print("   Пиши именно этому боту. Ctrl+C — остановить.")

    await bot.delete_webhook(drop_pending_updates=True)

    try:
        await dp.start_polling(bot)
    except TelegramConflictError:
        print(
            "\n❌ Уже запущена другая копия этого бота.\n"
            "   Закрой лишние вкладки Run в PyCharm / другие терминалы и запусти заново."
        )
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nБот остановлен.")
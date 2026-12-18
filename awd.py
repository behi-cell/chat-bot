from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, CommandStart
from openai import AsyncOpenAI
import asyncio
import os
from aiohttp import web


async def _healthcheck(request: web.Request) -> web.Response:
    return web.Response(text="OK")


async def start_web_server() -> None:
    app = web.Application()
    app.router.add_get("/", _healthcheck)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()


async def main() -> None:
    await start_web_server()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

# Вставьте свои ключи сюда
TELEGRAM_TOKEN = "9021949446:AAHRhszBhn8_VrRNcPs5zkMb9-wXNmU6mkE"
OPENROUTER_API_KEY = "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"

# Обязательно укажите /api/v1 в конце base_url
client = AsyncOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()

# Словарь для хранения истории диалога каждого пользователя
user_histories: dict[int, list[dict[str, str]]] = {}

SYSTEM_PROMPT = {"role": "system", "content": "Ты полезный и дружелюбный помощник."}
MAX_HISTORY_MESSAGES = 10  # Сколько последних сообщений хранить в памяти


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    user_histories[message.from_user.id] = [SYSTEM_PROMPT]
    await message.answer(
        "Привет! Я ИИ-бот на базе OpenRouter и помню контекст нашей беседы.\n"
        "Чтобы очистить память, отправь команду /clear."
    )


@dp.message(Command("clear"))
async def cmd_clear(message: types.Message):
    user_histories[message.from_user.id] = [SYSTEM_PROMPT]
    await message.answer("Память диалога очищена!")


@dp.message()
async def handle_message(message: types.Message):
    if not message.text:
        return

    user_id = message.from_user.id
    if user_id not in user_histories:
        user_histories[user_id] = [SYSTEM_PROMPT]

    # Добавляем сообщение пользователя в историю
    user_histories[user_id].append({"role": "user", "content": message.text})

    # Ограничиваем длину истории, сохраняя системный промпт в начале
    if len(user_histories[user_id]) > MAX_HISTORY_MESSAGES + 1:
        user_histories[user_id] = [SYSTEM_PROMPT] + user_histories[user_id][-MAX_HISTORY_MESSAGES:]

    await bot.send_chat_action(chat_id=message.chat.id, action="typing")

    try:
        response = await client.chat.completions.create(
            model="google/gemma-4-31b-it:free",
            messages=user_histories[user_id],
            # Если основная модель занята, OpenRouter автоматически переключится на запасную
            extra_body={
                "models": [
                    "google/gemma-4-31b-it:free",
                    "nvidia/nemotron-3.5-lightning:free",
                    "openrouter/free",
                ]
            },
        )
        reply = response.choices[0].message.content

        # Сохраняем ответ ассистента в историю
        user_histories[user_id].append({"role": "assistant", "content": reply})

        # Разбиваем длинный ответ на части по 4000 символов, если он превышает лимит Telegram
        for i in range(0, len(reply), 4000):
            await message.answer(reply[i : i + 4000])

    except Exception as e:
        # Убираем последнее сообщение пользователя из истории при сбое
        user_histories[user_id].pop()
        await message.answer(f"Произошла ошибка:\n{e}")


async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

import os
import json
import logging
import asyncio
from pathlib import Path
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, KeyboardButton, ReplyKeyboardMarkup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

import aiofiles

from openai_api import get_ai_feedback

# .env fayldan tokenlarni yuklash
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TELEGRAM_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN topilmadi. .env faylga qo‘shing.")

# Fayl yo‘li
BASE_DIR = Path(__file__).parent.parent
FEEDBACK_PATH = BASE_DIR / "data" / "feedback.json"

# Logging sozlamalari
logging.basicConfig(level=logging.INFO)

# Bot va Dispatcher
bot = Bot(
    token=TELEGRAM_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher(storage=MemoryStorage())

# 🔘 Asosiy menyu
main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🤖 AI bilan chat")],
        [KeyboardButton(text="🛒 Mahsulotlar")],
        [KeyboardButton(text="📞 Aloqa")]
    ],
    resize_keyboard=True
)

# 📁 Katalogni yaratish
async def setup_directories():
    FEEDBACK_PATH.parent.mkdir(parents=True, exist_ok=True)

# 💾 Fikrlarni JSON faylga saqlash
async def save_feedback(user_feedback: str, ai_response: str):
    new_entry = {
        "user_feedback": user_feedback,
        "ai_response": ai_response,
        "timestamp": asyncio.get_event_loop().time()
    }

    if not FEEDBACK_PATH.exists():
        async with aiofiles.open(FEEDBACK_PATH, mode='w', encoding='utf-8') as f:
            await f.write(json.dumps([], indent=4))

    try:
        async with aiofiles.open(FEEDBACK_PATH, mode='r', encoding='utf-8') as f:
            content = await f.read()
            try:
                data = json.loads(content) if content else []
            except json.JSONDecodeError:
                data = []

        data.append(new_entry)

        async with aiofiles.open(FEEDBACK_PATH, mode='w', encoding='utf-8') as f:
            await f.write(json.dumps(data, indent=4, ensure_ascii=False))
    except Exception as e:
        logging.error(f"Fikrni saqlashda xatolik: {e}")

# 🟢 /start komandasi
@dp.message(F.text == "/start")
async def handle_start(message: Message):
    await message.answer(
        "Salom! Men Matbaa Paper kompaniyasining sun'iy intellekt yordamchisiman. Har qanday savol va buyurtmalarda sizga ko‘maklashishga tayyorman. Quyidagi bo‘limlardan birini tanlang: 👇",
        reply_markup=main_menu
    )

# 🤖 AI bilan chat tugmasi
@dp.message(F.text == "🤖 AI bilan chat")
async def handle_ai_chat_start(message: Message):
    await message.answer("Savolingizni yozing. Sun'iy intellekt sizga javob beradi.")

# 🛒 Mahsulotlar tugmasi
@dp.message(F.text == "🛒 Mahsulotlar")
async def handle_products(message: Message):
    text = (
        "📦 Mahsulotlarimiz:\n\n"
        "• Qoplangan karton LC 3 (Ekonom)\n"
        "• Qoplangan karton LC 4 (Standart)\n"
        "• LC karton (past qoplamali)\n"
        "• HC karton (yuqori qoplamali)\n"
        "• Karton B2+ 100g / 120g\n"
        "• Karton K0 (tsellyuloza) / K1 (bo'yalgan)\n\n"
        "Batafsil ma’lumot uchun savolingizni yozing yoki biz bilan bog‘laning."
    )
    await message.answer(text)

# 📞 Aloqa tugmasi
@dp.message(F.text == "📞 Aloqa")
async def handle_contact(message: Message):
    text = (
        "📞 Aloqa ma’lumotlari:\n\n"
        "🏢 Manzil: Sanoatchilar ko'chasi, 19/2 uy\n"
        "📱 Telefon: +998 (62) 224-52-58\n"
        "📧 Email: paper@matbaa.uz\n"
        "🌐 Web: www.https://matbaa-paper.uz/"
    )
    await message.answer(text)

# ✉️ Foydalanuvchi AI'ga savol yuborganida
@dp.message(F.text)
async def handle_feedback(message: Message):
    if message.text in ["🤖 AI bilan chat", "🛒 Mahsulotlar", "📞 Aloqa"]:
        return

    user_feedback = message.text
    response_message = await message.answer("<i>So‘rovingiz qayta ishlanmoqda. Iltimos, kuting...</i>")

    try:
        ai_response = await get_ai_feedback(user_feedback)
        await save_feedback(user_feedback, ai_response)
        await response_message.edit_text(f"<b>Sun’iy intellekt javobi:</b>\n\n{ai_response}")
    except Exception as e:
        logging.error(f"Xatolik yuz berdi: {e}")
        await response_message.edit_text("<b>Xatolik!</b> Javob olishda muammo yuz berdi.")

# ▶️ Botni ishga tushurish
async def main():
    await setup_directories()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

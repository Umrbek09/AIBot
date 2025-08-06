# bot/openai_api.py

import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

from prompts import get_system_prompt, generate_feedback_prompt  # yangilangan import

# .env fayldan API kalitni yuklash
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# OpenAI mijozini yaratish
client = AsyncOpenAI(api_key=OPENAI_API_KEY)

# Asinxron javob qaytaruvchi funksiya
async def get_ai_feedback(prompt: str) -> str:
    system_prompt = get_system_prompt()
    user_prompt = generate_feedback_prompt(prompt)

    response = await client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.4,
        max_tokens=500
    )
    return response.choices[0].message.content.strip()

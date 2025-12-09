import openai
import time
from config import LOGS, PRESETS, URL, MAX_RETRIES
from database import get_mode
import logging
import re

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

logging.basicConfig(filename=LOGS, level=logging.ERROR,
                    format="%(asctime)s FILE: %(filename)s IN: %(funcName)s MESSAGE: %(message)s", filemode="w")

def ask_gpt(user_id, promt, last_messages):
    try:
        client = openai.OpenAI(
            base_url=URL,
            api_key="not-needed"
        )

        pres = get_mode(user_id)
        parameters = PRESETS[pres]

        response = client.chat.completions.create(
            model="deepseek-r1",
            messages=last_messages,
            **parameters
        )

        assistant_message = "" + response.choices[0].message.content
        print(assistant_message)

        reasoning_patterns = [
            r"^.*?(\n|.)*?(Давайте|Позвольте|Сначала|Я думаю|Мне нужно).*?\n\n",
            r"^.*?(\n|.)*?(Таким образом|Итак|В итоге|Следовательно):",
            r"\[Рассуждение\].*?\[/Рассуждение\]",
            r"<think>.*?</think>",
            r"^.*?(Размышляя|Рассуждая|Проанализировав).*?\n",
            r".*?</think>",
            r"</think>.*?</think>",
            r".*?<think>"
        ]

        cleaned = assistant_message
        for pattern in reasoning_patterns:
            cleaned = re.sub(pattern, '', cleaned, flags=re.DOTALL | re.IGNORECASE)

        return cleaned.strip()

    except Exception as e:
        logging.error(e)
        return "Ошибка получения ответа от нейросети"


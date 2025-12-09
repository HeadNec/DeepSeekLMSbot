import openai
import time
from config import LOGS, PRESETS, URL
from database import get_mode
import logging
import re
import pytesseract
from PIL import Image
import numpy as np
import cv2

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

        assistant_message = response.choices[0].message.content

        reasoning_patterns = [
            r"^.*?(\n|.)*?(Давайте|Позвольте|Сначала|Я думаю|Мне нужно).*?\n\n",
            r"^.*?(\n|.)*?(Таким образом|Итак|В итоге|Следовательно):",
            r"\[Рассуждение\].*?\[/Рассуждение\]",
            r"<think>.*?</think>",
            r"^.*?(Размышляя|Рассуждая|Проанализировав).*?\n",
            r".*?<think>"
        ]

        cleaned = assistant_message
        for pattern in reasoning_patterns:
            cleaned = re.sub(pattern, '', cleaned, flags=re.DOTALL | re.IGNORECASE)

        prefixes = ["Конечно,", "Итак,", "Таким образом,", "Ответ:", "Кратко:"]

        for prefix in prefixes:
            if cleaned.startswith(prefix):
                cleaned = cleaned[len(prefix):].strip()

        cleaned = re.sub(r'<think>.*?</think>', '', cleaned, flags=re.DOTALL)
        cleaned = re.sub(r'\[.*?\]', '', cleaned)  # Удаляем скобки

        return cleaned.strip()

    except Exception as e:
        logging.error(e)
        return "Ошибка получения ответа от нейросети"


def media_handler():
    image = cv2.imread('image.png')
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    text = pytesseract.image_to_string(thresh, lang='rus')

    text = text.split("\n")

    return " ".join(text)

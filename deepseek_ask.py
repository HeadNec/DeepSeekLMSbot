import openai
import time
from config import LOGS, PRESETS, URL, MAX_RETRIES
from database import get_mode
import logging
import re

logging.basicConfig(filename=LOGS, level=logging.ERROR,
                    format="%(asctime)s FILE: %(filename)s IN: %(funcName)s MESSAGE: %(message)s", filemode="w")

def gpt_ask(user_id, last_messages):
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

        symbol = "</think>"
        index = assistant_message.find(symbol)
        if index != -1:
            assistant_message = assistant_message[index + len(symbol):]

        return assistant_message


    except Exception as e:
        logging.error(e)
        return "Ошибка получения ответа от нейросети"


import requests
import time
from config import LOGS, URL, MAX_RETRIES
import logging

logging.basicConfig(filename=LOGS, level=logging.ERROR,
                    format="%(asctime)s FILE: %(filename)s IN: %(funcName)s MESSAGE: %(message)s", filemode="w")


def gpt_ask(user_id, last_messages):
    for attempt in range(MAX_RETRIES):
        try:
            payload = {
                "model": "deepseek-r1-0528-qwen3-8b",
                "messages": last_messages,
                "top_p": 0.5,
                "stream": False
            }

            response = requests.post(
                f"{URL}chat/completions",
                json=payload,
                timeout=90,
                headers={"Content-Type": "application/json"}
            )

            if response.status_code == 200:
                result = response.json()

                if "choices" not in result:
                    logging.error(f"Ответ не содержит 'choices': {result}")
                    if "response" in result:
                        assistant_message = result["response"]
                    elif "content" in result:
                        assistant_message = result["content"]
                    elif "message" in result:
                        assistant_message = result["message"]
                    else:
                        raise KeyError(f"Неизвестный формат ответа: {result}")
                else:
                    assistant_message = result["choices"][0]["message"]["content"]

                return assistant_message.strip()
            else:
                logging.error(f"HTTP {response.status_code}: {response.text}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(2 ** attempt)
                else:
                    return f"Ошибка сервера: {response.status_code}"

        except requests.exceptions.ConnectionError as e:
            logging.error(f"Ошибка подключения к {URL} (попытка {attempt + 1}): {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(2 ** attempt)
            else:
                return "Ошибка подключения к серверу нейросети"

        except requests.exceptions.Timeout as e:
            logging.error(f"Таймаут запроса (попытка {attempt + 1}): {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(1)
            else:
                return "Сервер нейросети не отвечает"

        except KeyError as e:
            logging.error(f"Ошибка парсинга ответа (попытка {attempt + 1}): {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(2 ** attempt)
            else:
                return "Ошибка обработки ответа от нейросети"

        except Exception as e:
            logging.error(f"Неизвестная ошибка (попытка {attempt + 1}): {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(2 ** attempt)
            else:
                return "Ошибка получения ответа от нейросети"

    return "Ошибка получения ответа от нейросети"
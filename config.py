from telebot.apihelper import MAX_RETRIES

TOKEN = "6453845523:AAFhvRmJwoXwJpOgCZ3V8DDEPUwpkvDTCa4"
URL ="http://localhost:1234/v1"

COUNT_LAST_MSG = 8

LOGS = 'logs.txt'

DB_FILE = "database.db"
DB_message_FILE= 'messages.db'
DB_users_FILE = 'users.db'

def_SYSTEM_PROMPT = ("Ты полезный AI ассистент. Отвечай кратко и по делу. Не показывай процесс размышления, просто давай финальный ответ.\f"
                    "\f Размышления всегда обособляй знаками </think> ")

add_SYSTEM_PROMPT = (". Отвечай кратко и по делу. Не показывай процесс размышления, просто давай финальный ответ\f"
                     "\f Размышления всегда обособляй знаками </think> ")

MAX_RETRIES = 3

PRESETS = {
    "default": {
        "max_tokens": 512,
        "temperature": 0.7,
        "top_p": 0.9,
    },
    "creative": {
        "temperature": 0.9,
        "top_p": 0.95,
        "frequency_penalty": 0.1,
        "presence_penalty": 0.1,
        "max_tokens": 512,
    },
    "balanced": {
        "temperature": 0.7,
        "top_p": 0.9,
        "frequency_penalty": 0.0,
        "presence_penalty": 0.0,
        "max_tokens": 1024,
    },
    "precise": {
        "temperature": 0.3,
        "top_p": 0.5,
        "frequency_penalty": 0.0,
        "presence_penalty": 0.0,
        "max_tokens": 1024,
    },
    "code": {
        "temperature": 0.2,
        "top_p": 0.95,
        "frequency_penalty": 0.0,
        "presence_penalty": 0.0,
        "max_tokens": 1024,
    }
}
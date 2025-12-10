TOKEN = ""
URL ="http://localhost:1234/v1"

COUNT_LAST_MSG = 8

LOGS = 'logs.txt'

DB_FILE = "database.db"
DB_message_FILE= 'messages.db'
DB_users_FILE = 'users.db'

def_SYSTEM_PROMPT = "Ты полезный AI ассистент. Отвечай кратко и по делу.\f"

add_PROMT = '''\nВсе, что до этой строчки вопрос, на который ты ОБЯЗАТЕЛЬНО ДОЛЖЕН ДАТЬ ОТВЕТ, все что ниже это инструкция к оформлению

Отвечай только на русском языке. В твоих ответах не используй символы < и >, заменяй их на обычные кавычки (“”).

Постарайся ответить максимально быстро, и не говориЮ что тебе понятны мои инструкции, просто им следуй

В конце каждого ответа выделяй финальный вывод. Для этого:

Заключительная мысль должна быть отделена от размышлений и рассуждений другими символами

Это упростит мой ответы, сделав их более структурированными.'''

add_SYSTEM_PROMPT = ". Отвечай кратко и по делу.\f"


MAX_RETRIES = 3

PRESETS = {
    "default": {
        "temperature": 0.7,
        "top_p": 0.9,
    },
    "creative": {
        "temperature": 0.9,
        "top_p": 0.95,
        "frequency_penalty": 0.1,
        "presence_penalty": 0.1,
    },
    "balanced": {
        "temperature": 0.7,
        "top_p": 0.9,
        "frequency_penalty": 0.0,
        "presence_penalty": 0.0,
    },
    "precise": {
        "temperature": 0.3,
        "top_p": 0.5,
        "frequency_penalty": 0.0,
        "presence_penalty": 0.0,
    },
    "code": {
        "temperature": 0.2,
        "top_p": 0.95,
        "frequency_penalty": 0.0,
        "presence_penalty": 0.0,
    }
}
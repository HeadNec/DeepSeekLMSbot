import sqlite3
import logging
from config import LOGS, DB_FILE, def_SYSTEM_PROMPT, COUNT_LAST_MSG, add_SYSTEM_PROMPT, add_PROMT

logging.basicConfig(filename=LOGS, level=logging.ERROR,
                    format="%(asctime)s FILE: %(filename)s IN: %(funcName)s MESSAGE: %(message)s", filemode="w")
path_to_db = DB_FILE


def create_database():
    try:
        with sqlite3.connect(path_to_db) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                message TEXT,
                role TEXT)
            ''')
            conn.commit()

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                mode TEXT,
                system_promt TEXT)
            ''')
            conn.commit()
            logging.info("DATABASE: База данных создана")
    except Exception as e:
        logging.error(e)
        return None

def add_message(user_id, full_message):
    try:
        with sqlite3.connect(path_to_db) as conn:
            cursor = conn.cursor()
            message, role= full_message
            cursor.execute('''
                    INSERT INTO messages (user_id, message, role) 
                    VALUES (?, ?, ?)''',
                           (user_id, message, role)
                           )
            conn.commit()
            logging.info(f"DATABASE: INSERT INTO messages "
                         f"VALUES ({user_id}, {message}, {role})")
    except Exception as e:
        logging.error(e)
        return None


def clean_data_user(user_id):
    try:
        with sqlite3.connect(path_to_db) as conn:
            cursor = conn.cursor()
            cursor.execute(f'''DELETE FROM messages WHERE user_id = ?''', (user_id,))
            conn.commit()
            logging.info(f"DATABASE: информация о сообщениях {user_id} отчищена")
    except Exception as e:
        logging.error(e)
        return 0


def set_mode(user_id, mode):
    try:
        with sqlite3.connect(path_to_db) as conn:
            cursor = conn.cursor()
            cursor.execute(f'''UPDATE users SET mode = ? WHERE user_id = ?''', (mode, user_id,))
            conn.commit()
            logging.info(f"DATABASE: UPDATE users "
                         f"VALUES ({user_id}, {mode}")
    except Exception as e:
        logging.error(e)
        return 0



def get_mode(user_id):
    try:
        with sqlite3.connect(path_to_db) as conn:
            cursor = conn.cursor()
            cursor.execute(f'''SELECT mode FROM users WHERE user_id = ?''', (user_id,))
            data = cursor.fetchone()
            logging.info(f"DATABASE: Из user у {user_id} полученно {data[0]} ")
            return data[0]
    except Exception as e:
        logging.error(e)
        return 0


def add_user(user_id, mode="default"):
    try:
        with sqlite3.connect(path_to_db) as conn:
            cursor = conn.cursor()
            cursor.execute(f'''INSERT INTO users (user_id, mode, system_promt)
                                    VALUES (?, ?, ?)''', (user_id, mode, def_SYSTEM_PROMPT,))
            conn.commit()
            logging.info(f"DATABASE: INSERT INTO users "
                         f"VALUES ({user_id}, {mode}")
    except Exception as e:
        logging.error(e)
        return 0


def set_system_promt(user_id, promt):
    try:
        with sqlite3.connect(path_to_db) as conn:
            promt = promt + add_SYSTEM_PROMPT
            cursor = conn.cursor()
            cursor.execute(f'''UPDATE users SET system_promt = ? WHERE user_id = ?''', (promt, user_id,))
            conn.commit()
            logging.info(f"DATABASE: UPDATE users "
                         f"VALUES ({user_id}, {promt}")
    except Exception as e:
        logging.error(e)
        return 0


def get_system_promt(user_id):
    try:
        with sqlite3.connect(path_to_db) as conn:
            cursor = conn.cursor()
            cursor.execute(f'''SELECT system_promt FROM users WHERE user_id = ?''', (user_id,))
            data = cursor.fetchone()
            logging.info(f"DATABASE: Из user у {user_id} полученно {data[0]} ")
            return data[0]
    except Exception as e:
        logging.error(e)
        return 0


def check_user(user_id, bd):
    try:
        with sqlite3.connect(path_to_db) as conn:
            cursor = conn.cursor()
            if bd == "users":
                cursor.execute(f'''SELECT id FROM users WHERE user_id = ?''', (user_id,))
                data = cursor.fetchone()
                logging.info(f"DATABASE: проверка наличия {user_id} в бд {bd}")
                return data

            if bd == "messages":
                cursor.execute(f'''SELECT id FROM messages WHERE user_id = ?''', (user_id,))
                data = cursor.fetchone()
                logging.info(f"DATABASE: проверка наличия {user_id} в бд {bd}")
                return data
    except Exception as e:
        logging.error(e)
        return None


def restart_user(user_id):
    try:
        with sqlite3.connect(path_to_db) as conn:
            cursor = conn.cursor()
            cursor.execute(f'''DELETE FROM users WHERE user_id = ?''', (user_id,))
            conn.commit()
            logging.info(f"DATABASE: информация о {user_id} отчищена")
    except Exception as e:
        logging.error(e)
        return 0


def select_n_last_messages(user_id, n_last_messages=COUNT_LAST_MSG):
    cont = get_system_promt(user_id)
    messages = [{'role': "system", 'content': cont}]
    try:
        with sqlite3.connect(path_to_db) as conn:
            cursor = conn.cursor()
            cursor.execute('''
            SELECT message, role FROM messages WHERE user_id=? ORDER BY id DESC LIMIT ?''',
                           (user_id, n_last_messages))
            data = cursor.fetchall()
            if data and data[0]:
                for message in reversed(data):
                    messages.append({'role': message[1], 'content': message[0]})
            return messages
    except Exception as e:
        logging.error(e)
        return messages


def give_start_prompt(user_id):
    from deepseek_ask import gpt_ask
    try:
        with sqlite3.connect(path_to_db) as conn:
            cursor = conn.cursor()
            role = 'user'
            message = "Настройся на работу, и выполняй указания ниже" + add_PROMT
            cursor.execute('''
                    INSERT INTO messages (user_id, message, role) 
                    VALUES (?, ?, ?)''',
                           (user_id, message, role)
                           )
            conn.commit()

            last_messages = select_n_last_messages(user_id)
            answer_gpt = gpt_ask(user_id, last_messages)
            full_gpt_message = [answer_gpt, 'assistant']
            add_message(user_id=user_id, full_message=full_gpt_message)

            logging.info(f"DATABASE: Нейросети даны указания")
    except Exception as e:
        logging.error(e)
        return None
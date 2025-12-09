import telebot
import logging
from telebot.types import ReplyKeyboardMarkup, KeyboardButton
from config import TOKEN, LOGS
from deepseek_LM_GPT import ask_gpt, media_handler
from database import (create_database, add_message, select_n_last_messages, clean_data_user, set_mode, add_user,
                      get_mode, set_system_promt, check_user, get_system_promt, restart_user)

logging.basicConfig(filename=LOGS, level=logging.ERROR, format="%(asctime)s FILE: %(filename)s IN: %(funcName)s MESSAGE: %(message)s", filemode="w")
bot = telebot.TeleBot(TOKEN)

markup1 = ReplyKeyboardMarkup(resize_keyboard=True)
markup1.add(KeyboardButton('/start'))
markup1.add(KeyboardButton('/help'))


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.from_user.id, "Привет! Отправь мне фото или текст, и я тебе отвечу! Но распознавание текста с фото не идеально и\f"
                                                "\fраспознает только русский язык.", reply_markup=markup1)
    create_database()
    user_id = message.from_user.id
    if check_user(user_id) == None:
        add_user(user_id)


@bot.message_handler(commands=['help'])
def help(message):
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    button1 = KeyboardButton("/set_mode")
    button2 = KeyboardButton("/clear")
    button3 = KeyboardButton("/set_system_promt")
    markup.add(button1, button2, button3)
    bot.send_message(message.from_user.id, "Чтобы приступить к общению, отправь мне сообщение или текст"
                                            "\n/set_mode - задаете пресет генерации"
                                            "\n/clear - очистить историю общения"
                                            "\n/set_system_promt - задает системный промт"
                                            "\n/restart - cбрасывает настройки"
                                            f"\n\nВаш текущий мод - {get_mode(message.from_user.id)}"
                                            f"\nВаш текущий системный промт - {get_system_promt(message.from_user.id)}", reply_markup=markup)


@bot.message_handler(commands=['set_mode'], content_types=["text"])
def change(message):
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    button1 = KeyboardButton("creative")
    button2 = KeyboardButton("balanced")
    button3 = KeyboardButton("precise")
    button4 = KeyboardButton("code")
    markup.add(button1, button2, button3, button4)
    bot.send_message(message.from_user.id, "Вы можете выбрать один пресетов параметров для генерации ниже\f"
                                            "\ncreative - творческий"
                                            "\nbalanced - сбалансированный"
                                            "\nprecise - точный"
                                            "\ncode - для написания кода", reply_markup=markup)
    bot.register_next_step_handler(message, change_mod)

def change_mod(message):
    user_id = message.from_user.id
    set_mode(user_id, message.text)
    bot.send_message(user_id, f"Ваш текущий пресет - {message.text}", reply_markup=markup1)


@bot.message_handler(commands=['clear'])
def clear(message):
    user_id = message.from_user.id
    clean_data_user(user_id)
    bot.send_message(user_id, "База данных отчищена", reply_markup=markup1)


@bot.message_handler(commands=['set_system_promt'], content_types=['text'])
def ask_system_promt(message):
    user_id = message.from_user.id
    bot.send_message(user_id, "Напишите ваш системный промт, который будет использоваться в последующих генерациях")
    bot.register_next_step_handler(message, system_promt)

def system_promt(message):
    user_id = message.from_user.id
    set_system_promt(user_id, message.text)
    bot.send_message(user_id, f"Ваш текущий системный промт - {message.text}", reply_markup=markup1)


@bot.message_handler(commands=['restart'])
def restart(message):
    user_id = message.from_user.id
    restart_user(user_id)
    add_user(user_id)
    bot.send_message(user_id, f"Ваши настройки сброшены", reply_markup=markup1)


@bot.message_handler(commands=['debug'])
def debug(message):
    with open("logs.txt", "rb") as f:
        bot.send_document(message.chat.id, f)


@bot.message_handler(content_types=['text'])
def handle_text(message):
    try:
        user_id = message.from_user.id

        full_user_message = [message.text, 'user']
        add_message(user_id=user_id, full_message=full_user_message)

        last_messages = select_n_last_messages(user_id)

        answer_gpt = ask_gpt(user_id, message.text, last_messages)

        if answer_gpt is None:
            bot.send_message(user_id, "Не удалось получить ответ от нейросети. Попробуйте позже.")
            return

        full_gpt_message = [answer_gpt, 'assistant']
        add_message(user_id=user_id, full_message=full_gpt_message)

        bot.send_message(user_id, answer_gpt, reply_to_message_id=message.id)

    except Exception as e:
        logging.error(f"Ошибка в handle_text: {e}")
        bot.send_message(message.from_user.id, "Не получилось ответить. Попробуй написать другое сообщение")


@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    try:
        file_id = message.photo[-1].file_id
        file_info = bot.get_file(file_id)

        downloaded_file = bot.download_file(file_info.file_path)

        with open("image.png", 'wb') as new_file:
            new_file.write(downloaded_file)

        user_id = message.from_user.id
        text = media_handler() + (". - Это текст извлеченный из картинки, дополни или убери лишнее самостоятельно и ОТВЕТЬ НА НЕГО")
        print(text)

        full_user_message = [text, 'user']
        add_message(user_id=user_id, full_message=full_user_message)

        last_messages = select_n_last_messages(user_id)

        answer_gpt = ask_gpt(user_id, text, last_messages)

        if answer_gpt is None:
            bot.send_message(user_id, "Не удалось получить ответ от нейросети. Попробуйте позже.")
            return

        full_gpt_message = [answer_gpt, 'assistant']
        add_message(user_id=user_id, full_message=full_gpt_message)

        bot.send_message(user_id, answer_gpt, reply_to_message_id=message.id)

    except Exception as e:
        logging.error(f"Ошибка в handle_photo: {e}")
        bot.send_message(message.from_user.id, "Не получилось ответить или распознать текст с фото. Попробуй написать другое сообщение")


@bot.message_handler(func=lambda: True)
def handler(message):
    bot.send_message(message.from_user.id, "Отправь мне текстовое сообщение, и я тебе отвечу")


bot.infinity_polling()
import telebot
from telebot import types

bot = telebot.TeleBot("9021949446:AAHRhszBhn8_VrRNcPs5zkMb9-wXNmU6mkE")

@bot.message_handler(commands=['start'])
def start(message):
    menu = types.ReplyKeyboardMarkup(resize_keyboard=True)
    menu.add("Задания по занятиям", "Планы")
    menu.add("Вопрос-ответ", "Полезные ссылки")
    bot.send_message(message.chat.id, "Добро пожаловать в ITLive-Бота!", reply_markup=menu)

@bot.message_handler(content_types=['text'])
def dat_otvet(message):
    matn = message.text

    if matn == "Задания по занятиям":
        bot.send_message(message.chat.id, "1. Закончить проектную работу по Биологии\n2. Pyhton и C++\n3. Начать учить функции")
    elif matn == "Планы":
        bot.send_message(message.chat.id, "1. Убраться дома\n2. Погулять вечером\n3. Лечь спать в 10")
    elif matn == "Вопрос-ответ":
        bot.send_message(message.chat.id, "Вопрос: Кто лучший игрок в CS2 в мире на данный момент?\nОтвет: molodoy")
    elif matn == "Полезные ссылки":
        bot.send_message(message.chat.id, "https://www.youtube.com/\nhttps://www.twitch.tv/\nhttps://www.olx.uz/")
    else:bot.send_message(message.chat.id, "Нет такой опции.")

bot.polling()





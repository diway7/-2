import telebot
import threading
import time

TOKEN = "9174559851:AAGeeIz_G-Du47372ZfHzRi3MS6LUkrJdOI"
bot = telebot.TeleBot(TOKEN)

water = {}
reminders = {}
goal = 2000

def reminder(user_id, minutes):
    seconds = minutes * 60
    while reminders.get(user_id) is True:
        time.sleep(seconds)
        if reminders.get(user_id) is True:
            bot.send_message(user_id, "Пора попить воды!")

@bot.message_handler(commands=["start"])
def start(message):
    user_id = message.chat.id
    water[user_id] = 0
    msg_text = (
        "Привет!\n"
        "Команды:\n"
        "/set_reminder [минуты] - установить таймер через сколько минут напоминать\n"
        "/status - посмотреть результат"
    )
    bot.send_message(user_id, msg_text)

@bot.message_handler(commands=["set_reminder"])
def set_reminder(message):
    user_id = message.chat.id
    try:
        minutes = int(message.text.split()[1])
        reminders[user_id] = True
        
        thread = threading.Thread(
            target=reminder,
            args=(user_id, minutes),
            daemon=True
        )
        thread.start()
        
        bot.send_message(user_id, f"Напоминание установлено каждые {minutes} минут.")
    except:
        bot.send_message(user_id, "Пример: /set_reminder 60")

@bot.message_handler(commands=["status"])
def status(message):
    user_id = message.chat.id
    total = water.get(user_id, 0)
    bot.send_message(user_id, f"Сегодня выпито: {total} мл.")

@bot.message_handler(func=lambda m: m.text.lower().startswith("drunk"))
def drunk(message):
    user_id = message.chat.id
    try:
        amount = int(message.text[5:].strip())
        water[user_id] = water.get(user_id, 0) + amount
        bot.send_message(user_id, f"Добавлено {amount} мл. Всего выпито: {water[user_id]} мл.")
    except:
        bot.send_message(user_id, "Напишите, например: drunk 250")

if __name__ == "__main__":
    bot.infinity_polling()
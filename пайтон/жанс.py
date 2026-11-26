import telebot
from telebot import types
import time
import threading

token = "ьаств"
bot = telebot.TeleBot(token)

norm = 2000 
user_data = {} 

def reminder(chat_id):
    
    while user_data.get(chat_id, {}).get('active', False):
        time.sleep(3600) 
       
        if user_data.get(chat_id, {}).get('active', False):
            try:
                bot.send_message(chat_id, "ВЫПЕЙ ВОДЫ 💧")
            except Exception as e:
                print(f"Ошибка отправки напоминания: {e}")

def save(message):
    chat_id = message.chat.id
    try:
        amount = int(message.text)
       
        if chat_id not in user_data:
            user_data[chat_id] = {'drunk': 0, 'active': True}
            
        user_data[chat_id]['drunk'] += amount
        drunk = user_data[chat_id]['drunk']
        
        if drunk >= norm:
            bot.send_message(chat_id, f"Ты это СДЕЛАЛ! 🎉 Выпито: {drunk} мл из {norm} мл.")
            user_data[chat_id]['drunk'] = 0  # Сброс прогресса
        else:
            remains = norm - drunk
            bot.send_message(chat_id, f"Отлично! Тебе осталось выпить {remains} мл.")
            
    except ValueError:
        bot.send_message(chat_id, "Это не цифры, бро! Введи количество числом (например, 250).")

@bot.message_handler(commands=["start"])
def start_message(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    item1 = types.KeyboardButton("ДЕРЖАТЬ НОРМУ")
    markup.add(item1)
    
    bot.send_message(
        message.chat.id, 
        "Привет! Этот бот поможет тебе выполнять суточную норму воды в день!", 
        reply_markup=markup
    )

@bot.message_handler(content_types=["text"])
def norm_water(message):
    chat_id = message.chat.id
    
    if message.text == "ДЕРЖАТЬ НОРМУ":
        if chat_id not in user_data:
            user_data[chat_id] = {'drunk': 0, 'active': True}
        else:
            user_data[chat_id]['active'] = True

        try:
            with open("ВОДЫ.jfif", "rb") as photo:
                bot.send_photo(chat_id, photo)
        except FileNotFoundError:
            pass

        threading.Thread(target=reminder, args=(chat_id,), daemon=True).start()

        markup2 = types.ReplyKeyboardMarkup(resize_keyboard=True)
        item2_1 = types.KeyboardButton("ВЫПИЛ")
        markup2.add(item2_1)

        bot.send_message(
            chat_id, 
            "Напоминания включены! Нажимай кнопку «ВЫПИЛ», когда попьешь.", 
            reply_markup=markup2
        )

    elif message.text == "ВЫПИЛ":
        much = bot.send_message(chat_id, "Сколько выпил (в мл)?")
        bot.register_next_step_handler(much, save)

if __name__ == "__main__":


    print("Бот запущен...")
    bot.infinity_polling()




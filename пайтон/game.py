from turtle import*
import telebot
import requests
from telebot import types

token = "8876827655:AAFgKogFAWXoVUQqGDOJ4bXVT_4FnQpNM48"

bot = telebot.TeleBot(token)
WEATHER_API_KEY = "4eeee448d0704c9ebcf151511261405"

text = """
    Доступные команды:
    /start — запуск бота
    /button - просто кнопка
    /compliment - даст комплимент
    /weather - погода в любимых городах
    /help — список команд
    """


@bot.message_handler(commands=['start'])
def start_message(message):
    bot.send_message(message.chat.id, 'Привет, красотка)')


@bot.message_handler(commands=['button'])
def button_message(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    item1 = types.KeyboardButton("Кнопка")
    markup.add(item1)
    bot.send_message(message.chat.id, 'Видишь кнопочку? Нажми на нее.', reply_markup=markup)


@bot.message_handler(commands=['compliment'])
def compliment_message(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    item2 = types.KeyboardButton("Комплиментик)")
    markup.add(item2)
    bot.send_message(message.chat.id, 'Вижу кому то скучно)', reply_markup=markup)


@bot.message_handler(commands=['help'])
def help_message(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    bot.send_message(message.chat.id, text, reply_markup=markup)


# --- НОВАЯ КОМАНДА /weather ---
@bot.message_handler(commands=['weather'])
def weather_command(message):
    markup = types.InlineKeyboardMarkup(row_width=2)
    # Кнопки для твоих городов
    btn1 = types.InlineKeyboardButton("Тараз", callback_data="forecast_Taraz")
    btn2 = types.InlineKeyboardButton("Алматы", callback_data="forecast_Almaty")
    btn3 = types.InlineKeyboardButton("Шымкент", callback_data="forecast_Shymkent")
    btn4 = types.InlineKeyboardButton("Астана", callback_data="forecast_Astana")
    btn5 = types.InlineKeyboardButton("Москва", callback_data="forecast_Moscow")

    markup.add(btn1, btn2, btn3, btn4, btn5)
    bot.send_message(message.chat.id, "Выбери город, чтобы увидеть прогноз на 3 дня: &#10024;", reply_markup=markup)


# Обработка нажатий на кнопки погоды
@bot.callback_query_handler(func=lambda call: call.data.startswith('forecast_'))
def callback_forecast(call):
    city = call.data.split('_')[1]
    report = get_forecast(city)
    bot.send_message(call.message.chat.id, report)
    # Уведомление в Telegram, что кнопка сработала
    bot.answer_callback_query(call.id)


@bot.message_handler(content_types=['text'])
def text_message(message):
    user_text = message.text.lower()

    if message.text == "Кнопка":
        bot.send_message(message.chat.id, "Умничка! Вижу у тебя острые глазки!)")

    elif message.text == "Комплиментик)":
        bot.send_message(message.chat.id,
                         "Раз тебе так скучно...Ну, я конечно не Қайрат Нұртас, но без тебя тоже как то жүрек ауырады")

    elif "погода" in user_text or "weather" in user_text:
        city = user_text.replace("погода", "").replace("weather", "").strip()

        if not city:
            bot.send_message(message.chat.id, "Напиши город, например: 'Погода Алматы'")
        else:
            weather_report = get_weather(city)
            bot.send_message(message.chat.id, weather_report)

    else:
        query = message.text
        bot.send_message(message.chat.id, f"Ищу картинку: {query}...")
        photo_url = f"https://loremflickr.com/800/600/{query}"

        try:
            bot.send_photo(message.chat.id, photo_url, caption=f"Вот фото по запросу: {query}")
        except Exception as e:
            bot.send_message(message.chat.id, "Ой, что-то пошло не так. Попробуй другой запрос.")


# Твоя функция погоды с обработкой ошибок
def get_weather(city):
    try:
        url = f'http://api.weatherapi.com/v1/current.json?key={WEATHER_API_KEY}&q={city}&aqi=no&lang=ru'
        response = requests.get(url)
        data = response.json()

        if 'error' not in data:
            location = data['location']['name']
            country = data['location']['country']
            current = data['current']
            weather_desc = current['condition']['text']
            temp = data['current']['temp_c']
            humidity = data['current']['humidity']
            wind_speed = data['current']['wind_kph']
            weather_report = (
                f'Сейчас в {location}, {country}:\n'
                f'Описание: {weather_desc}\n'
                f'Температура: {temp} C \n'
                f'Влажность: {humidity}% \n'
                f'Ветер: {wind_speed} км/ч \n'
            )
        else:
            weather_report = f"Красотка, я не нашла такой город: {city}. Проверь, правильно ли написано? &#10024;"
    except Exception:
        weather_report = 'Ошибка: не могу достучаться до сервера погоды.'
    return weather_report


# НОВАЯ функция для прогноза на 3 дня
def get_forecast(city):
    try:
        url = f'http://api.weatherapi.com/v1/forecast.json?key={WEATHER_API_KEY}&q={city}&days=3&aqi=no&lang=ru'
        response = requests.get(url)
        data = response.json()

        if 'error' not in data:
            location = data['location']['name']
            report = f"&#128197; Прогноз для {location} на 3 дня:\n"
            for day in data['forecast']['forecastday']:
                date = day['date']
                avg_temp = day['day']['avgtemp_c']
                cond = day['day']['condition']['text']
                report += f"\n&#9643;&#65039; {date}: {avg_temp}°C, {cond}"
            return report
        else:
            return f"Не удалось найти данные для города {city}."
    except Exception:
        return "Произошла ошибка при загрузке прогноза."


bot.infinity_polling()
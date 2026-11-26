import telebot
import requests

TELE_BOT_TOKEN = '8892050581:AAHRcoAChYuf9WZuS_OGJ5Fc6HPp4Pt6RJo'
WEATHER_API_KEY = 'c7ffcbf4ce3107ddf97fe05facaf2b7c'

bot = telebot.TeleBot(TELE_BOT_TOKEN)

def get_weather(city):
    try:
        url = f'http://api.weatherapi.com/v1/current.json?key=c7ffcbf4ce3107ddf97fe05facaf2b7c&q={city}'
        response = requests.get(url)
        data = response.json()

        if 'error' not in data:
            location = data['location']['name']
            country = data['location']['country']
            current = data['current']
            weather_desc = current['condition']['text']
            temp = current['temp_c']
            humidity = current['humidity']
            wind_speed = current['wind_kmh']
            weather_report = (
                f"Current weather in {location}, {country}: \n"
                f"Description: {weather_desc}\n"
                f"Temperature: {temp} C\n"
                f"Humidity: {humidity} %\n"
                f"Wind speed: {wind_speed} km/h\n"
            )
        else:
            weather_report = f"Error: {data['error']['message']} "
    except requests.exceptions.RequestException:
        weather_report = f"Error: can not report weather"
    return weather_report
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Привет!Я бот по-погодовскому: напиши название города и я покажу тебе его текущую погоду!")


@bot.message_handler(func = lambda message: True)
def send_weather(message):
    city = message.text.strip()
    weather_report = get_weather(city)
    bot.reply_to(message, weather_report)

bot.polling()
import os
import telebot
from google import genai
bot = telebot.TeleBot('8700363310:AAH693veHfUfyrEHVpYRdJ59IAwK1HFUssw')
client = genai.Client(api_key='твой_ключ_от_Google_GenAI')
tools = [{'type': 'google_search'}]
generation_config = {'temperature': 1, 'max_output_tokens': 65536, 'top_p': 0.95, 'thinking_level': 'high'}
system_instruction = 'Ты — помощник по программированию для новичков. Когда пользователь присылает задачу:\n1. Объясни суть задания простыми словами, без сложных терминов\n2. Дай краткую подсказку или направление мышления\n3. Предложи рабочее решение на указанном языке программирования с комментариями в коде\nОтвечай кратко, дружелюбно, без воды.'
def get_ai_response(user_message):
    interaction = client.interactions.create(model='models/gemini-2.0-flash', input=user_message, system_instruction=system_instruction, tools=tools, generation_config=generation_config)
    return interaction.steps[-1].content
def get_learning_tip(topic):
    tips = {"python": "Совет: изучи официальную документацию python.org перед решением задачи.", "default": "Совет: попробуй разбить задачу на маленькие шаги перед написанием кода."}
    return tips.get(topic.lower(), tips["default"])
user_state = {}

@bot.message_handler(commands=['start'])
def cmd_start(message):
    user_state[message.chat.id] = {"step": "idle"}
    bot.send_message(message.chat.id, "Привет! Я помогу с задачами по программированию. Используй /solve чтобы начать диалог.")

@bot.message_handler(commands=['help'])
def cmd_help(message):
    bot.send_message(message.chat.id, "/solve - решить задачу по шагам\n/learn - полезные ссылки\n/reset - сбросить диалог")

@bot.message_handler(commands=['learn'])
def cmd_learn(message):
    resources = "Полезные ссылки по программированию на Python:\n1. https://python.org\n2. https://realpython.com"
    bot.send_message(message.chat.id, resources)

@bot.message_handler(commands=['reset'])
def cmd_reset(message):
    user_state[message.chat.id] = {"step": "idle"}
    bot.send_message(message.chat.id, "Диалог сброшен.")

@bot.message_handler(commands=['solve'])
def cmd_solve(message):
    user_state[message.chat.id] = {"step": "ask_topic"}
    bot.send_message(message.chat.id, "На каком языке программирования задача? (например: python)")

@bot.message_handler(content_types=['text'])
def handle_message(message):
    chat_id = message.chat.id
    state = user_state.get(chat_id, {"step": "idle"})
    step = state.get("step", "idle")
    if step == "ask_topic":
        state["topic"] = message.text
        state["step"] = "ask_task"
        user_state[chat_id] = state
        bot.send_message(chat_id, "Опиши саму задачу подробно.")
    elif step == "ask_task":
        state["task"] = message.text
        state["step"] = "show_tip"
        user_state[chat_id] = state
        tip = get_learning_tip(state["topic"])
        bot.send_message(chat_id, tip)
        bot.send_message(chat_id, "Готов получить решение? Напиши 'да' для продолжения.")
    elif step == "show_tip":
        if message.text.strip().lower() == "да":
            prompt = f"Язык: {state['topic']}. Задача: {state['task']}."
            ai_response = get_ai_response(prompt)
            bot.send_message(chat_id, ai_response)
            state["step"] = "idle"
            user_state[chat_id] = state
        else:
            bot.send_message(chat_id, "Напиши 'да' когда будешь готов.")
    else:
        ai_response = get_ai_response(message.text)
        bot.send_message(chat_id, ai_response)
bot.polling(none_stop=True)
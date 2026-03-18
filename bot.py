import telebot
import sqlite3
import os

# ТВОИ ДАННЫЕ
TOKEN = "8287133559:AAH2mL6dpvD5zTf2j7xVxmf37yyavcw98DM"
ADMIN_ID = 8206361478

bot = telebot.TeleBot(TOKEN)

def init_db():
    conn = sqlite3.connect("users.db", check_same_thread=False)
    conn.execute('''CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY, q1 TEXT, q2 TEXT, q3 TEXT)''')
    conn.commit()
    conn.close()
    print("✅ БД готова")

def save_user(user_id, q, answer):
    conn = sqlite3.connect("users.db", check_same_thread=False)
    conn.execute(f"REPLACE INTO users (user_id, {q}) VALUES (?, ?)", (user_id, answer))
    conn.commit()
    conn.close()

@bot.message_handler(commands=['start'])
def start(message):
    markup = telebot.types.ReplyKeyboardMarkup()
    btn = telebot.types.KeyboardButton("📝 Заполнить заявку")
    markup.add(btn)
    bot.send_message(message.chat.id, "🐘 PabloLockTeam\nНажми кнопку:", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "📝 Заполнить заявку")
def q1_handler(message):
    bot.send_message(message.chat.id, "1️⃣ Твой Telegram (@username):")
    bot.register_next_step_handler(message, process_q1)

def process_q1(message):
    save_user(message.from_user.id, "q1", message.text)
    bot.send_message(message.chat.id, "2️⃣ Сколько времени готов уделять?")

@bot.message_handler(func=lambda m: True)
def handle_answers(message):
    user_id = message.from_user.id
    
    # Проверяем какая это заявка
    conn = sqlite3.connect("users.db", check_same_thread=False)
    row = conn.execute("SELECT q1 FROM users WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    
    if not row or not row[0]:  # q1 пустая
        save_user(user_id, "q1", message.text)
        bot.send_message(message.chat.id, "2️⃣ Сколько времени готов уделять?")
    else:
        conn = sqlite3.connect("users.db", check_same_thread=False)
        row = conn.execute("SELECT q1,q2,q3 FROM users WHERE user_id=?", (user_id,)).fetchone()
        conn.close()
        
        if not row[1]:  # q2 пустая
            save_user(user_id, "q2", message.text)
            bot.send_message(message.chat.id, "3️⃣ Есть опыт?")
        elif not row[2]:  # q3 пустая
            save_user(user_id, "q3", message.text)
            
            # Отправляем админу
            conn = sqlite3.connect("users.db", check_same_thread=False)
            data = conn.execute("SELECT q1,q2,q3 FROM users WHERE user_id=?", (user_id,)).fetchone()
            conn.close()
            
            if data:
                msg = f"📩 ЗАЯВКА #{user_id}\n\n📱 {data[0]}\n⏰ {data[1]}\n💼 {data[2]}"
                bot.send_message(ADMIN_ID, msg)
            
            bot.send_message(message.chat.id, "✅ Заявка отправлена!")
        else:
            bot.send_message(message.chat.id, "✅ Уже отправлено!")

if __name__ == "__main__":
    init_db()
    print("🚀 Бот запущен!")
    bot.polling(none_stop=True)

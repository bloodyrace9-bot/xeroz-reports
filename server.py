import os
import asyncio
import random
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from telethon import TelegramClient, functions, types
from telethon.sessions import StringSession  # <-- ГЛАВНОЕ

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)

# ================== НАСТРОЙКИ ==================
# Твои данные для входа в Telegram
API_ID = 36761667
API_HASH = '8d88298dfa1b02a674699084615c6e35'

# СЮДА ВСТАВЬ СТРОКУ, КОТОРУЮ ПОЛУЧИЛ ИЗ СКРИПТА В ШАГЕ 1
# ВАЖНО: НИКОМУ ЕЁ НЕ ПОКАЗЫВАЙ
STRING_SESSION = '1ApWapzMBu6WyRX2pYiZyqlDbzWKe6-x5T92QSp8XFgPEAUrOh-EZ8cjioHqJ9Qq58K3Sylb_1oacQ1jWBxYkTaFVvgODF5aIKljJ1__nngEV9t0qLDQMv_dUL5JLMuVwPZ4DvX4GQCdwSIUG8kj1ZC5S5joMRMng4qcqqe0LQ8xZTtrzjH0YinbVTczjh9qBHxVZ5yfHP2AabAAo0coF3DVuVC2OMT0kth9ecMUNhdeEr6stWsiAtyIqn8fajgW_K6SdH3Oh7t7JyHIBu7WyFxBaDUWg-XE9qnX6CdOA0UczBDl99lKHJ6YC2LYp6dCZrjfxKdZdZ-ZLgOzuS_kqjmjGp_jWqw0='

REPORT_TEXT = "Открытый доксинг бот: Прописка, паспортные данные, номера телефонов, ИИН, родственники, кредитная история. Прошу принять меры."
# =============================================

active_attacks = {}

# Создаём клиент, используя StringSession
# С его помощью код на сервере становится "похож" на твой аккаунт Telegram
client = TelegramClient(StringSession(STRING_SESSION), API_ID, API_HASH)

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/report', methods=['POST'])
def add_report():
    data = request.json
    print(f"📝 Запрос на @{data.get('bot')}")
    return jsonify({'success': True})

@app.route('/api/execute_report', methods=['POST'])
def execute_report():
    data = request.json
    bot = data.get('bot')
    if bot in active_attacks:
        return jsonify({'success': False, 'error': 'Уже в работе'})
    
    # Запускаем асинхронную задачу
    async def run():
        await send_reports(bot)
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(run())
    
    return jsonify({'success': True})

async def send_reports(target_bot):
    """Отправка жалоб с помощью StringSession"""
    active_attacks[target_bot] = True
    target = target_bot.replace('@', '')
    successful = 0
    report_reason = types.InputReportReasonPersonalDetails()

    try:
        # Подключаемся к Telegram под твоим аккаунтом, используя StringSession
        await client.connect()
        if not await client.is_user_authorized():
            print("❌ Ошибка: Сессия не активна!")
            return

        print(f"🚀 Атака на @{target}...")
        # Отправляем 4 жалобы
        for i in range(4):
            try:
                await client(functions.account.ReportPeerRequest(
                    peer=target,
                    reason=report_reason,
                    message=REPORT_TEXT
                ))
                successful += 1
                print(f"✅ Жалоба {i+1}/4")
                await asyncio.sleep(random.uniform(2, 3))
            except Exception as e:
                print(f"❌ Ошибка: {e}")
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
    finally:
        del active_attacks[target_bot]
        print(f"🏁 Атака завершена. Жалоб: {successful}")

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
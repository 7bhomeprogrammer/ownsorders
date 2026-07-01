from flask import Flask, request, jsonify, render_template, send_from_directory
from telegram import Bot
from telegram.error import TelegramError
import os

try:
    from telegram.constants import ParseMode
except ImportError:
    from telegram import ParseMode

app = Flask(__name__, template_folder='templates', static_folder='static')


def load_env_file(env_path=None):
    candidates = []
    if env_path:
        candidates.append(env_path)
    candidates.extend([
        os.path.join(app.root_path, '.env'),
        os.path.join(app.root_path, '.env.example'),
    ])

    for path in candidates:
        if not path or not os.path.exists(path):
            continue
        loaded = {}
        with open(path, encoding='utf-8') as fh:
            for raw_line in fh:
                line = raw_line.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                if key:
                    os.environ[key] = value
                    loaded[key] = value
        return loaded

    return {}


load_env_file()


def get_telegram_client():
    load_env_file()
    token = os.getenv('TELEGRAM_TOKEN', '').strip()
    chat_id = os.getenv('TELEGRAM_CHAT_ID', '').strip()
    bot = Bot(token=token) if token else None
    return bot, chat_id

stats = {
    'messages_received': 0,
    'last_sender': None,
}

@app.route('/')
def index():
    return render_template('about.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/images/<path:filename>')
def serve_image(filename):
    return send_from_directory(os.path.join(app.root_path, 'images'), filename)

@app.route('/send-message', methods=['POST'])
def send_message():
    data = request.get_json(force=True)
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    phone = data.get('phone', '').strip()
    telegram = data.get('telegram', '').strip()
    message = data.get('message', '').strip()

    if not name or not email or not phone or not telegram:
        return jsonify({'error': 'Заполните имя, email, телефон и Telegram.'}), 400

    if not telegram.startswith('@'):
        telegram = '@' + telegram

    stats['messages_received'] += 1
    stats['last_sender'] = {
        'name': name,
        'email': email,
        'phone': phone,
        'telegram': telegram,
    }

    text = (
        f"<b>Новое сообщение с сайта</b>\n"
        f"<b>Имя:</b> {name}\n"
        f"<b>Email:</b> {email}\n"
        f"<b>Телефон:</b> {phone}\n"
        f"<b>Telegram:</b> {telegram}\n"
        f"<b>Сообщение:</b> {message or '—'}"
    )

    bot, chat_id = get_telegram_client()

    if not bot or not chat_id:
        return jsonify({'error': 'Telegram не настроен на сервере.'}), 500

    try:
        bot.send_message(chat_id=chat_id, text=text, parse_mode=ParseMode.HTML)
        return jsonify({'success': True})
    except TelegramError as e:
        message = str(e)
        if "bot can't send messages to the bot" in message.lower():
            message = 'Нельзя отправлять сообщения в чат самого бота. Укажите в TELEGRAM_CHAT_ID ваш реальный Telegram ID или ID группы, где есть бот.'
        return jsonify({'error': 'Ошибка отправки в Telegram: ' + message}), 500

@app.route('/stats', methods=['GET'])
def stats_view():
    return jsonify(stats)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

from flask import Flask, request

from config import TELEGRAM_WEBHOOK_SECRET
from telegram_commands import TelegramCommands


app = Flask(__name__)

commands = None


@app.route("/telegram", methods=["POST"])
def telegram_webhook():

    global commands

    secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token")

    if secret != TELEGRAM_WEBHOOK_SECRET:
        return "Unauthorized", 403

    update = request.get_json(silent=True)

    if not update:
        return "OK", 200

    message = update.get("message")

    if not message:
        return "OK", 200

    chat_id = message["chat"]["id"]
    text = message.get("text", "").strip().lower()

    if commands is not None:
        commands.handle(chat_id, text)

    return "OK", 200


def start_webhook(command_handler):

    global commands

    commands = command_handler

    app.run(
        host="0.0.0.0",
        port=8443,
        debug=False,
        use_reloader=False
    )
import requests
import threading
import time

from config import BOT_TOKEN, GROUP_ID


class TelegramCommands:

    def __init__(self, security):

        self.security = security

        self.url = f"https://api.telegram.org/bot{BOT_TOKEN}"

        self.offset = None

    def start(self):

        threading.Thread(
            target=self.listen,
            daemon=True
        ).start()

    def listen(self):

        print("Telegram Command Listener Started")

        while True:

            try:

                response = requests.get(
                    f"{self.url}/getUpdates",
                    params={
                        "timeout": 30,
                        "offset": self.offset
                    },
                    timeout=35
                ).json()

                for update in response.get("result", []):

                    self.offset = update["update_id"] + 1

                    message = update.get("message")

                    if not message:
                        continue

                    chat_id = message["chat"]["id"]

                    # Ignore all chats except your security group
                    if chat_id != GROUP_ID:
                        continue

                    text = message.get("text", "").strip().lower()

                    self.handle(chat_id, text)

            except Exception as e:

                print("Telegram Error:", e)
                time.sleep(2)

    def reply(self, chat_id, text):

        try:

            requests.post(
                f"{self.url}/sendMessage",
                data={
                    "chat_id": chat_id,
                    "text": text
                },
                timeout=10
            )

        except Exception as e:

            print("Reply Error:", e)

    def handle(self, chat_id, text):

        if text == "/help":

            self.reply(
                chat_id,
                "Available Commands:\n\n"
                "/arm living\n"
                "/disarm living\n"
                "/status"
            )

        elif text == "/arm living":

            self.security.arm()

            self.reply(
                chat_id,
                "✅ Living Room Armed"
            )

        elif text == "/disarm living":

            self.security.disarm()

            self.reply(
                chat_id,
                "🛑 Living Room Disarmed"
            )

        elif text == "/status":

            status = (
                "🟢 Armed"
                if self.security.is_armed()
                else "🔴 Disarmed"
            )

            self.reply(
                chat_id,
                f"Living Room\n{status}"
            )

        else:

            self.reply(
                chat_id,
                "❌ Unknown Command\nType /help"
            )
import requests
import threading
import time

from config import BOT_TOKEN, GROUP_ID


class TelegramCommands:

    def __init__(
        self,
        security,
        cameras,
        telegram
    ):
        self.cameras = cameras
        self.telegram = telegram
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

                    if chat_id != GROUP_ID:
                        continue

                    text = message.get("text", "").strip().lower()

                    self.handle(chat_id, text)

            except Exception as e:

                print(e)
                time.sleep(2)

    def reply(self, chat_id, text):

        requests.post(
            f"{self.url}/sendMessage",
            data={
                "chat_id": chat_id,
                "text": text
            }
        )

    def handle(self, chat_id, text):

        if text == "/help":

            self.reply(
                chat_id,
                "/arm living\n"
                "/arm staircase\n"
                "/arm main\n"
                "/arm all\n\n"
                "/disarm living\n"
                "/disarm staircase\n"
                "/disarm main\n"
                "/disarm all\n\n"
                "/snapshot living\n"
                "/snapshot staircase\n"
                "/snapshot main\n\n"
                "/status"
            )

        elif text.startswith("/arm"):

            self.arm(chat_id, text)

        elif text.startswith("/disarm"):

            self.disarm(chat_id, text)

        elif text == "/status":

            status = ""

            for name, system in self.security.items():

                state = "🟢 Armed" if system.is_armed() else "🔴 Disarmed"

                status += f"{name.title()} : {state}\n"

            self.reply(chat_id, status)
            
        elif text.startswith("/snapshot"):
            self.snapshot(chat_id, text)
        else:

            self.reply(chat_id, "Unknown Command")

    def snapshot(self, chat_id, text):

        parts = text.split()

        if len(parts) != 2:

            self.reply(
                chat_id,
                "Usage:\n/snapshot living\n/snapshot staircase\n/snapshot main"
            )
            return

        target = parts[1]

        if target not in self.cameras:

            self.reply(chat_id, "Unknown camera")
            return

        frame = self.cameras[target].get_frame()

        if frame is None:

            self.reply(
                chat_id,
                "Camera Offline"
            )
            return

        names = {
            "living": "Living Room",
            "staircase": "Staircase",
            "main": "Main Gate"
        }

        self.telegram.send_snapshot(
            frame,
            names[target]
        )

    def arm(self, chat_id, text):

        target = text.split()[1]

        if target == "all":

            for system in self.security.values():
                system.arm()

            self.reply(chat_id, "✅ All Cameras Armed")
            return

        if target in self.security:

            self.security[target].arm()

            self.reply(
                chat_id,
                f"✅ {target.title()} Armed"
            )

    def disarm(self, chat_id, text):

        target = text.split()[1]

        if target == "all":

            for system in self.security.values():
                system.disarm()

            self.reply(chat_id, "🛑 All Cameras Disarmed")
            return

        if target in self.security:

            self.security[target].disarm()

            self.reply(
                chat_id,
                f"🛑 {target.title()} Disarmed"
            )
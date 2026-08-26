import requests
import threading
import time

from logger import logger
from config import BOT_TOKEN, GROUP_ID


class TelegramCommands:

    def __init__(
        self,
        security,
        cameras,
        telegram,
        frames
    ):

        self.cameras = cameras
        self.telegram = telegram
        self.security = security
        self.frames = frames

        self.url = f"https://api.telegram.org/bot{BOT_TOKEN}"

        self.offset = None

    def start(self):

        threading.Thread(
            target=self.listen,
            daemon=True
        ).start()

    def listen(self):

        logger.info("Telegram Command Listener Started")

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

                    text = message.get(
                        "text",
                        ""
                    ).strip().lower()

                    self.handle(
                        chat_id,
                        text
                    )

            except Exception as e:

                logger.error(
                    f"Telegram Listener: {e}"
                )

                time.sleep(2)

    def reply(
        self,
        chat_id,
        text
    ):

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

            logger.error(
                f"Telegram Reply: {e}"
            )

    def handle(
        self,
        chat_id,
        text
    ):

        if text == "/help":

            self.reply(
                chat_id,
                "/arm living\n"
                "/arm staircase\n"
                "/arm main\n"
                "/arm (all)\n\n"
                "/disarm living\n"
                "/disarm staircase\n"
                "/disarm main\n"
                "/disarm (all)\n\n"
                "/snapshot living\n"
                "/snapshot staircase\n"
                "/snapshot main\n"
                "/snapshot all\n\n"
                "/status"
            )

        elif text.startswith("/arm"):

            self.arm(
                chat_id,
                text
            )

        elif text.startswith("/disarm"):

            self.disarm(
                chat_id,
                text
            )

        elif text == "/status":

            status = ""

            for name, system in self.security.items():

                state = (
                    "🟢 Armed"
                    if system.is_armed()
                    else "🔴 Disarmed"
                )

                status += (
                    f"{name.title()} : {state}\n"
                )

            self.reply(
                chat_id,
                status
            )

        elif text.startswith("/snapshot"):

            self.snapshot(
                chat_id,
                text
            )

        else:

            self.reply(
                chat_id,
                "Unknown Command"
            )

    def snapshot(
        self,
        chat_id,
        text
    ):

        parts = text.split()

        if len(parts) != 2:

            self.reply(
                chat_id,
                "Usage:\n"
                "/snapshot living\n"
                "/snapshot staircase\n"
                "/snapshot main\n"
                "/snapshot all"
            )

            return

        target = parts[1]

        names = {
            "living": "Living Room",
            "staircase": "Staircase",
            "main": "Main Gate"
        }

        # ==========================================
        # Snapshot All Cameras
        # ==========================================

        if target == "all":

            sent = 0

            now = time.time()

            for key in self.cameras:

                data = self.frames.get(key)

                if (
                    data is None
                    or now - data["timestamp"] > 5
                ):
                    continue

                frame = data["frame"]

                self.telegram.send_snapshot(
                    frame,
                    names[key]
                )

                sent += 1

            self.reply(
                chat_id,
                f"📷 Sending {sent} snapshot(s)..."
            )

            return

        # ==========================================
        # Single Camera Snapshot
        # ==========================================

        if target not in self.cameras:

            self.reply(
                chat_id,
                "Unknown camera"
            )

            return

        data = self.frames.get(target)

        if (
            data is None
            or time.time() - data["timestamp"] > 5
        ):

            self.reply(
                chat_id,
                "Camera Offline"
            )

            return

        self.telegram.send_snapshot(
            data["frame"],
            names[target]
        )

        self.reply(
            chat_id,
            f"📷 Snapshot requested from {names[target]}"
        )

    def arm(
        self,
        chat_id,
        text
    ):

        parts = text.split()

        if len(parts) == 1:

            for system in self.security.values():
                system.arm()

            self.reply(
                chat_id,
                "✅ All Cameras Armed"
            )

            return

        target = parts[1]

        if target == "all":

            for system in self.security.values():
                system.arm()

            self.reply(
                chat_id,
                "✅ All Cameras Armed"
            )

            return

        if target in self.security:

            self.security[target].arm()

            self.reply(
                chat_id,
                f"✅ {target.title()} Armed"
            )

        else:

            self.reply(
                chat_id,
                "Unknown camera"
            )

    def disarm(
        self,
        chat_id,
        text
    ):

        parts = text.split()

        if len(parts) == 1:

            for system in self.security.values():
                system.disarm()

            self.reply(
                chat_id,
                "🛑 All Cameras Disarmed"
            )

            return

        target = parts[1]

        if target == "all":

            for system in self.security.values():
                system.disarm()

            self.reply(
                chat_id,
                "🛑 All Cameras Disarmed"
            )

            return

        if target in self.security:

            self.security[target].disarm()

            self.reply(
                chat_id,
                f"🛑 {target.title()} Disarmed"
            )

        else:

            self.reply(
                chat_id,
                "Unknown camera"
            )
import cv2
import requests
import threading

from config import BOT_TOKEN, GROUP_ID


class TelegramBot:

    def __init__(self):

        self.url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"

    def send_alert(
        self,
        frame,
        location,
        objects
    ):

        threading.Thread(
            target=self._send,
            args=(
                frame.copy(),
                location,
                objects.copy()
            ),
            daemon=True
        ).start()

    def send_snapshot(
        self,
        frame,
        location
    ):

        threading.Thread(
            target=self._send_snapshot,
            args=(
                frame.copy(),
                location
            ),
            daemon=True
        ).start()

    def _send_snapshot(
        self,
        frame,
        location
    ):

        success, buffer = cv2.imencode(".jpg", frame)

        if not success:
            return

        try:

            requests.post(
                self.url,
                data={
                    "chat_id": GROUP_ID,
                    "caption":
                        f"📷 SNAPSHOT\n\n"
                        f"📍 {location}"
                },
                files={
                    "photo": (
                        "snapshot.jpg",
                        buffer.tobytes(),
                        "image/jpeg"
                    )
                },
                timeout=10
            )

        except Exception as e:

            print(e)

    def _send(
        self,
        frame,
        location,
        objects
    ):

        success, buffer = cv2.imencode(".jpg", frame)

        if not success:
            return

        names = []

        if "person" in objects:
            names.append("PERSON")

        if "car" in objects:
            names.append("CAR")

        if "motorcycle" in objects:
            names.append("MOTORCYCLE")

        caption = (
            "🚨 "
            + " + ".join(names)
            + " DETECTED\n\n"
            + f"📍 {location}"
        )

        try:

            requests.post(
                self.url,
                data={
                    "chat_id": GROUP_ID,
                    "caption": caption
                },
                files={
                    "photo": (
                        "intruder.jpg",
                        buffer.tobytes(),
                        "image/jpeg"
                    )
                },
                timeout=10
            )

        except Exception as e:

            print(e)
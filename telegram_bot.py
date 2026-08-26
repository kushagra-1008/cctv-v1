import cv2
import requests
import threading
import time

from logger import logger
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

        success, buffer = cv2.imencode(
            ".jpg",
            frame
        )

        if not success:

            logger.error(
                "Telegram: Failed to encode snapshot"
            )

            return

        for attempt in range(1, 3):

            try:

                response = requests.post(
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

                if response.ok:

                    return

                logger.error(
                    f"Telegram snapshot failed "
                    f"(attempt {attempt}/2): "
                    f"HTTP {response.status_code}"
                )

            except Exception as e:

                logger.error(
                    f"Telegram snapshot failed "
                    f"(attempt {attempt}/2): {e}"
                )

            if attempt < 2:

                time.sleep(2)

        logger.error(
            f"Telegram snapshot permanently failed "
            f"after 2 attempts ({location})"
        )

    def _send(
        self,
        frame,
        location,
        objects
    ):

        success, buffer = cv2.imencode(
            ".jpg",
            frame
        )

        if not success:

            logger.error(
                "Telegram: Failed to encode alert image"
            )

            return

        caption = (
            "🚨 PERSON DETECTED\n\n"
            f"📍 {location}"
        )

        for attempt in range(1, 4):

            try:

                response = requests.post(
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

                if response.ok:

                    return

                logger.error(
                    f"Telegram alert failed "
                    f"(attempt {attempt}/3): "
                    f"HTTP {response.status_code}"
                )

            except Exception as e:

                logger.error(
                    f"Telegram alert failed "
                    f"(attempt {attempt}/3): {e}"
                )

            if attempt < 3:

                time.sleep(2 * attempt)

        logger.error(
            f"Telegram alert permanently failed "
            f"after 3 attempts ({location})"
        )
import time
from logger import logger
from config import (
    ALERT_INTERVAL,
    ABSENCE_TIMEOUT,
    CONFIRM_FRAMES,
)


class SecuritySystem:

    def __init__(self, telegram_bot):

        self.telegram_bot = telegram_bot

        self.person_present = False

        self.last_alert_time = 0
        self.last_seen_time = 0

        self.consecutive_person_frames = 0

        self.armed = False

    def process(
        self,
        detected,
        objects,
        frame,
        location
    ):

        if not self.armed:
            return

        now = time.time()

        # ==========================
        # OBJECT DETECTED
        # ==========================

        if detected:

            self.consecutive_person_frames += 1
            self.last_seen_time = now

            # First Alert
            if (
                not self.person_present
                and self.consecutive_person_frames >= CONFIRM_FRAMES
            ):

                self.person_present = True
                self.last_alert_time = now

                self.telegram_bot.send_alert(
                    frame,
                    location,
                    objects
                )

                logger.alert(f"FIRST ALERT ({location})")

            # Reminder
            elif (
                self.person_present
                and now - self.last_alert_time >= ALERT_INTERVAL
            ):

                self.last_alert_time = now

                self.telegram_bot.send_alert(
                    frame,
                    location,
                    objects
                )

                logger.info(f"REMINDER ({location})")

        # ==========================
        # NOTHING DETECTED
        # ==========================

        else:

            self.consecutive_person_frames = 0

            if (
                self.person_present
                and now - self.last_seen_time >= ABSENCE_TIMEOUT
            ):

                self.person_present = False

                logger.success(f"Rearmed ({location})")

    def arm(self):

        self.armed = True

    def disarm(self):

        self.armed = False

    def is_armed(self):

        return self.armed
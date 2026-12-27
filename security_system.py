import time

from config import ALERT_INTERVAL, ABSENCE_TIMEOUT
from logger import logger


class SecuritySystem:
    """Maintains independent presence and notification state for one camera."""

    def __init__(self, event_sender):
        self.event_sender = event_sender
        self.person_present = False
        self.last_alert_time = 0.0
        self.last_seen_time = 0.0

        # The first event in every presence cycle is always a photo.
        self.next_notification_has_image = True

        self.armed = False

    def process(self, detected, objects, frame, location):
        if not self.armed:
            return

        now = time.time()

        if detected:
            self.last_seen_time = now

            if not self.person_present:
                self.person_present = True
                self.last_alert_time = 0.0
                self.next_notification_has_image = True
                logger.alert(f"PERSON DETECTED ({location})")

            # First alert is immediate. Subsequent alerts are spaced by
            # ALERT_INTERVAL and alternate photo, text, photo, text...
            due = (
                self.last_alert_time == 0.0
                or now - self.last_alert_time >= ALERT_INTERVAL
            )

            if due:
                include_image = self.next_notification_has_image
                accepted = self.event_sender.publish(
                    frame=frame,
                    include_image=include_image,
                    objects=objects,
                    detected_at=now,
                )

                # Advance the schedule only after the event enters the
                # per-camera delivery queue. If full, retry on next detection.
                if accepted:
                    self.last_alert_time = now
                    self.next_notification_has_image = not include_image
                    kind = "PHOTO" if include_image else "TEXT"
                    logger.info(f"{kind} ALERT QUEUED ({location})")

        elif (
            self.person_present
            and now - self.last_seen_time >= ABSENCE_TIMEOUT
        ):
            self._reset_presence(location)

    def _reset_presence(self, location):
        self.person_present = False
        self.last_alert_time = 0.0
        self.last_seen_time = 0.0
        self.next_notification_has_image = True
        logger.success(f"Rearmed ({location}) after {ABSENCE_TIMEOUT}s absence")

    def _clear_presence_state(self):
        self.person_present = False
        self.last_alert_time = 0.0
        self.last_seen_time = 0.0
        self.next_notification_has_image = True

    def arm(self):
        if not self.armed:
            self._clear_presence_state()
            self.armed = True
            logger.info("Security system armed")

    def disarm(self):
        self.armed = False
        self._clear_presence_state()
        logger.info("Security system disarmed")

    def is_armed(self):
        return self.armed

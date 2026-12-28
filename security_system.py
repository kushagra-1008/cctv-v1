import threading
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
        self.next_notification_has_image = True
        self.armed = False
        self._lock = threading.RLock()

    def process(self, detected, objects, frame, location):
        with self._lock:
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

                    # Advance only after this camera's queue accepts the event.
                    if accepted:
                        self.last_alert_time = now
                        self.next_notification_has_image = not include_image
                        kind = "PHOTO" if include_image else "TEXT"
                        logger.info(f"{kind} ALERT QUEUED ({location})")

            else:
                self._check_absence_locked(now, location)

    def check_absence(self, location):
        """Check expiry even when a camera has no fresh frame."""
        with self._lock:
            if self.armed:
                self._check_absence_locked(time.time(), location)

    def _check_absence_locked(self, now, location):
        if self.person_present and now - self.last_seen_time >= ABSENCE_TIMEOUT:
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
        with self._lock:
            if not self.armed:
                self._clear_presence_state()
                self.armed = True
                logger.info("Security system armed")

    def disarm(self):
        with self._lock:
            self.armed = False
            self._clear_presence_state()
            logger.info("Security system disarmed")

    def is_armed(self):
        with self._lock:
            return self.armed

    def is_person_present(self):
        with self._lock:
            return self.person_present

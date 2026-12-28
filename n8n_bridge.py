import json
import queue
import threading
import time
import uuid
from datetime import datetime, timezone

import cv2
import requests

from config import N8N_WEBHOOK_URL
from logger import logger


class CameraEventSender:
    """Sends one camera's alert events to n8n without blocking YOLO."""

    def __init__(self, camera_key, camera_name, max_pending=4):
        if not N8N_WEBHOOK_URL:
            raise RuntimeError("N8N_WEBHOOK_URL is missing from the environment")

        self.camera_key = camera_key
        self.camera_name = camera_name
        self.pending = queue.Queue(maxsize=max_pending)
        self.worker = threading.Thread(
            target=self._run,
            name=f"n8n-{camera_key}",
            daemon=True,
        )
        self.worker.start()

    def publish(self, frame, include_image, objects=None, detected_at=None):
        timestamp = detected_at or time.time()
        event = {
            "event_id": str(uuid.uuid4()),
            "event_type": "person_detected",
            "camera_key": self.camera_key,
            "camera_name": self.camera_name,
            "detected_at": datetime.fromtimestamp(
                timestamp, timezone.utc
            ).isoformat(),
            "notification_type": "photo" if include_image else "text",
            "objects": objects or [],
        }

        image = frame.copy() if include_image and frame is not None else None

        try:
            self.pending.put_nowait((event, image))
            logger.info(
                f"n8n event queued ({self.camera_name}, "
                f"{event['notification_type']}, {event['event_id']})"
            )
            return True
        except queue.Full:
            logger.error(
                f"n8n queue full ({self.camera_name}); "
                f"event {event['event_id']} was not queued"
            )
            return False

    def _run(self):
        while True:
            event, frame = self.pending.get()
            try:
                self._deliver(event, frame)
            finally:
                self.pending.task_done()

    def _deliver(self, event, frame):
        files = None
        if frame is not None:
            encoded, buffer = cv2.imencode(".jpg", frame)
            if not encoded:
                logger.error(
                    f"Could not encode alert image ({self.camera_name}, "
                    f"{event['event_id']})"
                )
                return
            files = {
                "image": (
                    f"{self.camera_key}-{event['event_id']}.jpg",
                    buffer.tobytes(),
                    "image/jpeg",
                )
            }

        data = {"event": json.dumps(event)}

        for attempt in range(1, 4):
            try:
                response = requests.post(
                    N8N_WEBHOOK_URL,
                    data=data,
                    files=files,
                    timeout=(3, 20),
                )
                response.raise_for_status()

                # n8n may return an empty response or a JSON acknowledgement.
                if response.headers.get("content-type", "").startswith(
                    "application/json"
                ):
                    body = response.json()
                    if isinstance(body, dict) and body.get("ok") is False:
                        raise RuntimeError(
                            body.get("message", "n8n rejected the event")
                        )

                logger.success(
                    f"n8n accepted event ({self.camera_name}, "
                    f"{event['notification_type']}, {event['event_id']})"
                )
                return

            except Exception as exc:
                logger.error(
                    f"n8n delivery failed ({self.camera_name}, "
                    f"attempt {attempt}/3): {exc}"
                )
                if attempt < 3:
                    time.sleep(attempt * 2)

        logger.error(
            f"n8n delivery permanently failed ({self.camera_name}, "
            f"{event['event_id']})"
        )

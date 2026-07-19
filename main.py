import cv2
import time
from telegram_commands import TelegramCommands
from config import CAMERAS, DETECTION_FPS, SHOW_WINDOW
from camera import HikvisionCamera
from detector import PersonDetector
from telegram_bot import TelegramBot
from security_system import SecuritySystem

camera = HikvisionCamera(CAMERAS["Living Room"])

detector = PersonDetector()

telegram = TelegramBot()

security = SecuritySystem(telegram)

commands = TelegramCommands(security)
commands.start()
last_detection_time = 0

annotated_frame = None

try:

    while True:

        frame = camera.get_frame()

        if frame is None:
            print("Camera offline")
            time.sleep(1)
            continue

        now = time.time()

        if now - last_detection_time >= 1 / DETECTION_FPS:

            person_detected, annotated_frame = detector.detect(frame)

            security.process(
                person_detected,
                frame,
                "Living Room"
            )

            last_detection_time = now

        # Show preview only if enabled
        if SHOW_WINDOW:

            if annotated_frame is None:
                annotated_frame = frame

            cv2.imshow("Living Room", annotated_frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

except KeyboardInterrupt:
    print("\nStopping...")

finally:

    camera.session.close()

    if SHOW_WINDOW:
        cv2.destroyAllWindows()
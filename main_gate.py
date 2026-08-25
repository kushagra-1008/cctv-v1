import cv2
import time
from telegram_commands import TelegramCommands
from config import (
    CAMERAS,
    DETECTION_FPS,
    SHOW_WINDOW,
)
import threading
from telegram_webhook import start_webhook
from camera import HikvisionCamera
from detector import PersonDetector
from telegram_bot import TelegramBot
from security_system import SecuritySystem
from logger import logger

# ==========================================
# Cameras
# ==========================================

main_camera = HikvisionCamera(
    CAMERAS["Main Gate"]["channel"]
)

# ==========================================
# AI Detector
# ==========================================

detector = PersonDetector()


# ==========================================
# Telegram
# ==========================================

telegram = TelegramBot()


# ==========================================
# Security Systems
# ==========================================

security_systems = {
    "main": SecuritySystem(telegram)
}


# ==========================================
# Telegram Commands
# ==========================================

cameras = {
    "main": main_camera
}

commands = TelegramCommands(
    security_systems,
    cameras,
    telegram
)

threading.Thread(
    target=start_webhook,
    args=(commands,),
    daemon=True
).start()


# ==========================================
# Detection Timers
# ==========================================

main_last_detection = 0

# ==========================================
# Preview Frames
# ==========================================

main_preview = None

print("\n======================================")
print(" HOME SECURITY SYSTEM")
print("======================================")
print("Main Gate    : Ready")
print("Telegram     : Ready")
print("Waiting for commands...\n")


try:

    while True:

        now = time.time()

        # ==================================
        # Main Gate
        # ==================================

        frame = main_camera.get_frame()

        if frame is not None:

            if now - main_last_detection >= 1 / DETECTION_FPS:

                detected, objects, main_preview = detector.detect(
                    frame,
                    CAMERAS["Main Gate"]["classes"],
                    show_roi=True
                )

                security_systems["main"].process(
                    detected,
                    objects,
                    main_preview,
                    "Main Gate"
                )

                main_last_detection = now

            if SHOW_WINDOW:

                if main_preview is None:
                    main_preview = frame

                cv2.imshow(
                    "Main Gate",
                    main_preview
                )

        else:

            logger.error("Main Gate Offline")

        if SHOW_WINDOW:

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

except KeyboardInterrupt:

    logger.info("Stopping...")

finally:

    main_camera.session.close()

    if SHOW_WINDOW:
        cv2.destroyAllWindows()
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


def camera_worker(camera, name, frames):

    while True:

        frame = camera.get_frame()

        if frame is not None:
            frames[name] = frame

        else:
            time.sleep(1)

# ==========================================
# Cameras
# ==========================================

living_camera = HikvisionCamera(
    CAMERAS["Living Room"]["channel"]
)

stair_camera = HikvisionCamera(
    CAMERAS["Staircase"]["channel"]
)

main_camera = HikvisionCamera(
    CAMERAS["Main Gate"]["channel"]
)


frames = {
    "living": None,
    "staircase": None,
    "main": None
}

threading.Thread(
    target=camera_worker,
    args=(living_camera, "living", frames),
    daemon=True
).start()

threading.Thread(
    target=camera_worker,
    args=(stair_camera, "staircase", frames),
    daemon=True
).start()

threading.Thread(
    target=camera_worker,
    args=(main_camera, "main", frames),
    daemon=True
).start()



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
    "living": SecuritySystem(telegram),
    "staircase": SecuritySystem(telegram),
    "main": SecuritySystem(telegram)
}


# ==========================================
# Telegram Commands
# ==========================================

cameras = {
    "living": living_camera,
    "staircase": stair_camera,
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

living_last_detection = 0
stair_last_detection = 0
main_last_detection = 0

last_offline_log = {
    "living": 0,
    "staircase": 0,
    "main": 0
}

# ==========================================
# Preview Frames
# ==========================================

living_preview = None
stair_preview = None
main_preview = None

print("\n======================================")
print(" HOME SECURITY SYSTEM")
print("======================================")
print("Main Gate    : Ready")
print("Living Room  : Ready")
print("Staircase    : Ready")
print("Telegram     : Ready")
print("Waiting for commands...\n")


try:

    while True:

        now = time.time()

        # ==================================
        # Living Room
        # ==================================

        frame = frames["living"]

        if frame is not None:

            if now - living_last_detection >= 1 / DETECTION_FPS:

                detected,objects, living_preview = detector.detect(
                    frame,
                    CAMERAS["Living Room"]["classes"]
                )

                security_systems["living"].process(
                    detected,
                    objects,
                    living_preview,
                    "Living Room"
                )

                living_last_detection = now

            if SHOW_WINDOW:

                if living_preview is None:
                    living_preview = frame

                cv2.imshow(
                    "Living Room",
                    living_preview
                )

        else:
            if now - last_offline_log["living"] >= 5:
                logger.error("Living Room Offline")
                last_offline_log["living"] = now

        # ==================================
        # Staircase
        # ==================================

        frame = frames["staircase"]

        if frame is not None:

            if now - stair_last_detection >= 1 / DETECTION_FPS:

                detected, objects, stair_preview = detector.detect(
                    frame,
                    CAMERAS["Staircase"]["classes"]
                )

                security_systems["staircase"].process(
                    detected,
                    objects,
                    stair_preview,
                    "Staircase"
                )

                stair_last_detection = now

            if SHOW_WINDOW:

                if stair_preview is None:
                    stair_preview = frame

                cv2.imshow(
                    "Staircase",
                    stair_preview
                )

        else:
            if now - last_offline_log["staircase"] >= 5:
                logger.error("Staircase Offline")
                last_offline_log["staircase"] = now

        # ==================================
        # Main Gate
        # ==================================

        frame = frames["main"]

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
            if now - last_offline_log["main"] >= 5:
                logger.error("Main Gate Offline")
                last_offline_log["main"] = now
                
        if SHOW_WINDOW:

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

except KeyboardInterrupt:

    logger.info("Stopping...")

finally:

    living_camera.session.close()
    stair_camera.session.close()
    main_camera.session.close()

    if SHOW_WINDOW:
        cv2.destroyAllWindows()
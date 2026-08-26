import cv2
import time
import threading

from telegram_commands import TelegramCommands
from config import CAMERAS, DETECTION_FPS, SHOW_WINDOW
from camera import HikvisionCamera
from detector import PersonDetector
from telegram_bot import TelegramBot
from security_system import SecuritySystem
from logger import logger


FRAME_TIMEOUT = 5


def camera_worker(camera, frames):
    while True:
        frame = camera.get_frame()

        if frame is not None:
            frames["main"] = {
                "frame": frame,
                "timestamp": time.time()
            }
        else:
            time.sleep(1)


main_camera = HikvisionCamera(
    CAMERAS["Main Gate"]["channel"]
)

frames = {
    "main": None
}

threading.Thread(
    target=camera_worker,
    args=(main_camera, frames),
    daemon=True
).start()

detector = PersonDetector()

telegram = TelegramBot()

security = {
    "main": SecuritySystem(telegram)
}

cameras = {
    "main": main_camera
}

commands = TelegramCommands(
    security,
    cameras,
    telegram,
    frames
)

commands.start()

last_detection = 0
last_offline_log = 0
preview = None

print("\n======================================")
print(" HOME SECURITY SYSTEM")
print("======================================")
print("Main Gate    : Ready")
print("Telegram     : Ready")
print("Waiting for commands...\n")


try:
    while True:

        now = time.time()
        data = frames["main"]

        if (
            data is not None
            and now - data["timestamp"] <= FRAME_TIMEOUT
        ):

            frame = data["frame"]

            if now - last_detection >= 1 / DETECTION_FPS:

                detected, objects, preview = detector.detect(
                    frame,
                    CAMERAS["Main Gate"]["classes"],
                    show_roi=True
                )

                security["main"].process(
                    detected,
                    objects,
                    preview,
                    "Main Gate"
                )

                last_detection = now

            if SHOW_WINDOW:

                if preview is None:
                    preview = frame

                cv2.imshow(
                    "Main Gate",
                    preview
                )

        else:

            if now - last_offline_log >= 5:

                logger.error(
                    "Main Gate Offline"
                )

                last_offline_log = now

        if SHOW_WINDOW:

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break


except KeyboardInterrupt:

    logger.info("Stopping...")


finally:

    main_camera.session.close()

    if SHOW_WINDOW:
        cv2.destroyAllWindows()
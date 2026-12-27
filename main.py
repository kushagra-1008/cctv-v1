import cv2
import time
import threading

from telegram_commands import TelegramCommands
from config import (
    CAMERAS,
    IDLE_DETECTION_FPS,
    MOTION_DETECTION_FPS,
    PERSON_DETECTION_FPS,
    MOTION_ACTIVE_SECONDS,
    MOTION_MIN_AREA_RATIO,
    SHOW_WINDOW,
)
from camera import HikvisionCamera
from detector import PersonDetector
from telegram_bot import TelegramBot
from security_system import SecuritySystem
from logger import logger


# ==========================================
# Camera Configuration
# ==========================================

FRAME_TIMEOUT = 5


# ==========================================
# Camera Worker
# ==========================================

def camera_worker(camera, name, frames, motion_state):

    previous_gray = None

    while True:

        frame = camera.get_frame()

        if frame is not None:

            # Lightweight motion estimation on a small image; YOLO is not run here.
            small = cv2.resize(frame, (320, 180))
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            gray = cv2.GaussianBlur(gray, (5, 5), 0)

            if previous_gray is not None:

                difference = cv2.absdiff(previous_gray, gray)
                _, motion_mask = cv2.threshold(
                    difference,
                    25,
                    255,
                    cv2.THRESH_BINARY
                )

                changed_ratio = (
                    cv2.countNonZero(motion_mask) / motion_mask.size
                )

                if changed_ratio >= MOTION_MIN_AREA_RATIO:
                    motion_state[name] = time.time()

            previous_gray = gray

            frames[name] = {
                "frame": frame,
                "timestamp": time.time()
            }

        else:

            time.sleep(1)


def get_detection_interval(camera_key, now, motion_state, security_systems):

    # Keep the faster rate while a person is confirmed.
    if security_systems[camera_key].person_present:
        fps = PERSON_DETECTION_FPS

    # Increase sampling briefly after visual motion.
    elif now - motion_state[camera_key] <= MOTION_ACTIVE_SECONDS:
        fps = MOTION_DETECTION_FPS

    # Idle cameras only need an occasional check.
    else:
        fps = IDLE_DETECTION_FPS

    return 1.0 / fps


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


# ==========================================
# Camera Frames
# ==========================================

frames = {
    "living": None,
    "staircase": None,
    "main": None
}

motion_state = {
    "living": 0,
    "staircase": 0,
    "main": 0
}


threading.Thread(
    target=camera_worker,
    args=(living_camera, "living", frames, motion_state),
    daemon=True
).start()

threading.Thread(
    target=camera_worker,
    args=(stair_camera, "staircase", frames, motion_state),
    daemon=True
).start()

threading.Thread(
    target=camera_worker,
    args=(main_camera, "main", frames, motion_state),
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
    telegram,
    frames
)

commands.start()


# ==========================================
# Detection Timers
# ==========================================

living_last_detection = 0
stair_last_detection = 0
main_last_detection = 0


# ==========================================
# Offline Log Timers
# ==========================================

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

        data = frames["living"]

        if (
            data is not None
            and now - data["timestamp"] <= FRAME_TIMEOUT
        ):

            frame = data["frame"]

            if now - living_last_detection >= get_detection_interval(
                "living", now, motion_state, security_systems
            ):

                detected, objects, living_preview = detector.detect(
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

                logger.error(
                    "Living Room Offline"
                )

                last_offline_log["living"] = now


        # ==================================
        # Staircase
        # ==================================

        data = frames["staircase"]

        if (
            data is not None
            and now - data["timestamp"] <= FRAME_TIMEOUT
        ):

            frame = data["frame"]

            if now - stair_last_detection >= get_detection_interval(
                "staircase", now, motion_state, security_systems
            ):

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

                logger.error(
                    "Staircase Offline"
                )

                last_offline_log["staircase"] = now


        # ==================================
        # Main Gate
        # ==================================

        data = frames["main"]

        if (
            data is not None
            and now - data["timestamp"] <= FRAME_TIMEOUT
        ):

            frame = data["frame"]

            if now - main_last_detection >= get_detection_interval(
                "main", now, motion_state, security_systems
            ):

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

                logger.error(
                    "Main Gate Offline"
                )

                last_offline_log["main"] = now


        # ==================================
        # OpenCV
        # ==================================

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
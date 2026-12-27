import cv2
import time
import threading

from config import (
    CAMERAS,
    IDLE_DETECTION_FPS,
    CANDIDATE_DETECTION_FPS,
    SHOW_WINDOW,
)
from camera import HikvisionCamera
from detector import PersonDetector
from n8n_bridge import CameraEventSender
from control_api import ControlAPI
from security_system import SecuritySystem
from logger import logger


# ==========================================
# Camera Configuration
# ==========================================

FRAME_TIMEOUT = 5


# ==========================================
# Camera Worker
# ==========================================

def camera_worker(camera, name, frames):

    while True:

        frame = camera.get_frame()

        if frame is not None:

            frames[name] = {
                "frame": frame,
                "timestamp": time.time()
            }

        else:

            time.sleep(1)


def get_detection_interval(camera_key, security_systems):

    security_system = security_systems[camera_key]

    # Once a person is detected, keep sampling at 2 FPS.
    if security_system.is_person_present():
        fps = CANDIDATE_DETECTION_FPS

    # No person candidate: use low-frequency idle sampling.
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
# n8n Event Bridge and Security Systems
# ==========================================

camera_names = {
    "living": "Living Room",
    "staircase": "Staircase",
    "main": "Main Gate",
}

event_senders = {
    key: CameraEventSender(key, name)
    for key, name in camera_names.items()
}

security_systems = {
    key: SecuritySystem(event_senders[key])
    for key in camera_names
}

control_api = ControlAPI(security_systems, frames)
control_api.start()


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
print("n8n Bridge   : Ready")
print("Control API  : Ready")
print("Monitoring cameras...\n")


try:

    while True:

        now = time.time()

        # Expire each camera's presence cycle even if its frame feed is stale.
        security_systems["living"].check_absence("Living Room")
        security_systems["staircase"].check_absence("Staircase")
        security_systems["main"].check_absence("Main Gate")

        # ==================================
        # Living Room
        # ==================================

        data = frames["living"]

        if (
            data is not None
            and now - data["timestamp"] <= FRAME_TIMEOUT
        ):

            frame = data["frame"]

            if now - living_last_detection >= get_detection_interval("living", security_systems):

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

            if now - stair_last_detection >= get_detection_interval("staircase", security_systems):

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

            if now - main_last_detection >= get_detection_interval("main", security_systems):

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

    control_api.stop()

    living_camera.session.close()
    stair_camera.session.close()
    main_camera.session.close()

    if SHOW_WINDOW:
        cv2.destroyAllWindows()
# ==========================================
# Hikvision DVR
# ==========================================

USERNAME = "admin"
PASSWORD = "admin@1234"
IP = "192.168.1.6"

# ==========================================
# Cameras
# ==========================================

CAMERAS = {
    "Living Room": {
        "channel": 201,
        "classes": [0]
    },

    "Staircase": {
        "channel": 601,
        "classes": [0]
    },

    "Main Gate": {
        "channel": 401,
        "classes": [0]
    }
}

# ==========================================
# Telegram
# ==========================================

BOT_TOKEN = "8667410997:AAFaHZJXRIqo3yPoi9Qxi725uJzjsc3os08"
GROUP_ID = -5404443843


# ==========================================
# Detection
# ==========================================

MODEL_PATH = "models/yolo11n.pt"

ALERT_INTERVAL = 5
ABSENCE_TIMEOUT = 3
CONFIRM_FRAMES = 2

# Adaptive YOLO sampling rates (per camera)
IDLE_DETECTION_FPS = 0.5       # One detection every 2 seconds
MOTION_DETECTION_FPS = 2.0     # Increase sampling while motion is present
PERSON_DETECTION_FPS = 3.0     # Increase sampling while a person is confirmed

MOTION_ACTIVE_SECONDS = 8      # Keep elevated sampling briefly after motion
MOTION_MIN_AREA_RATIO = 0.015  # Changed pixels required to classify a frame as motion

# ==========================================
# Display
# ==========================================

SHOW_WINDOW = False

# ==========================================
# Main Gate ROI
# ==========================================

SHOW_ROI = True

MAIN_GATE_ROI = [
    (10, 400),
    (220, 170),
    (550, 200),
    (500, 550),
    (10, 550)
]
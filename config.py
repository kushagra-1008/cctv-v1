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
CANDIDATE_DETECTION_FPS = 2.0 # Recheck quickly after the first person detection
PERSON_DETECTION_FPS = 3.0    # Continue faster checks while a person is confirmed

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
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
        "channel": 101,
        "classes": [0, 2, 3]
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
CONFIRM_FRAMES = 1

DETECTION_FPS = 3

# ==========================================
# Display
# ==========================================

SHOW_WINDOW = False

# ==========================================
# Main Gate ROI
# ==========================================

SHOW_ROI = False

MAIN_GATE_ROI = [
    (0, 250),
    (300, 180),
    (300, 20),
    (700, 650),
    (0, 720)
]
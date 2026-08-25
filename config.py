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
TELEGRAM_WEBHOOK_SECRET = "cctv_webhook_7f92Kx91mQ4pL8z"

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

SHOW_ROI = True

MAIN_GATE_ROI = [
    (10, 400),
    (220, 170),
    (550, 200),
    (500, 550),
    (10, 550)
]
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
    "Main Gate": 101,
    "Living Room": 201,
    "Staircase": 601,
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
CONFIRM_FRAMES = 3

DETECTION_FPS = 3

# ==========================================
# Display
# ==========================================

SHOW_WINDOW = False
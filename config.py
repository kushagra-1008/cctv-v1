import os

from dotenv import load_dotenv

load_dotenv(override=True)

# ==========================================
# Hikvision DVR
# ==========================================

USERNAME = os.getenv("USERNAME")
PASSWORD = os.getenv("PASSWORD")
IP = os.getenv("IP", "192.168.1.6")

if not USERNAME or not PASSWORD:
    raise RuntimeError(
        "Set USERNAME and PASSWORD in your local .env file. "
        "See .env.example."
    )

# ==========================================
# n8n integration
# ==========================================

N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "").strip()
CONTROL_API_KEY = os.getenv("CONTROL_API_KEY", "").strip()
CONTROL_API_HOST = "0.0.0.0"
CONTROL_API_PORT = int(os.getenv("CONTROL_API_PORT", "8765"))

if not N8N_WEBHOOK_URL:
    raise RuntimeError("Set N8N_WEBHOOK_URL in your local .env file.")

if len(CONTROL_API_KEY) < 24:
    raise RuntimeError(
        "Set a random CONTROL_API_KEY of at least 24 characters in .env."
    )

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
# Detection and alert scheduling
# ==========================================

MODEL_PATH = "models/yolo11n.pt"
CONFIDENCE_THRESHOLD = 0.39

ALERT_INTERVAL = 5
ABSENCE_TIMEOUT = 30

# Adaptive YOLO sampling rates (per camera)
IDLE_DETECTION_FPS = 0.5
CANDIDATE_DETECTION_FPS = 2.0

# ==========================================
# Display
# ==========================================

SHOW_WINDOW = False

# ==========================================
# Main Gate ROI
# ==========================================

SHOW_ROI = False

MAIN_GATE_ROI = [
    (30, 300),   # Left-middle corner
    (60, 225),   # Upper-left corner
    (540, 254),  # Upper-right corner
    (499, 565),  # Lower-right corner
    (33, 560)    # Lower-left corner
]

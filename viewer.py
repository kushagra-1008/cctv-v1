import cv2
import numpy as np
import requests
from requests.auth import HTTPDigestAuth
from ultralytics import YOLO

USERNAME = "admin"
PASSWORD = "admin@1234"
IP = "192.168.1.6"
CHANNEL = 201  # Camera 2

url = f"http://{IP}/ISAPI/Streaming/channels/{CHANNEL}/picture"

session = requests.Session()
session.auth = HTTPDigestAuth(USERNAME, PASSWORD)

model = YOLO("yolo11n.pt")

while True:
    response = session.get(url)

    img = np.frombuffer(response.content, dtype=np.uint8)
    frame = cv2.imdecode(img, cv2.IMREAD_COLOR)
    cv2.imwrite("intruder.jpg", frame)
    print("Saved")
    
    if frame is None:
        continue

    results = model(frame, classes=[0], verbose=False)

    annotated = results[0].plot()

    cv2.imshow("Camera 2", annotated)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()
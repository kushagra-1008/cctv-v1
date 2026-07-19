from ultralytics import YOLO
import cv2

from config import MODEL_PATH


CLASS_NAMES = {
    0: "person",
    2: "car",
    3: "motorcycle"
}


COLORS = {
    0: (0, 255, 0),      # Green
    2: (255, 0, 0),      # Blue
    3: (0, 255, 255)     # Yellow
}


class PersonDetector:

    def __init__(self):

        self.model = YOLO(MODEL_PATH)

    def detect(self, frame, classes):

        results = self.model(
            frame,
            classes=classes,
            verbose=False
        )

        annotated = frame.copy()

        objects = []

        boxes = results[0].boxes

        for box in boxes:

            cls = int(box.cls[0])
            conf = float(box.conf[0])

            if cls not in CLASS_NAMES:
                continue

            name = CLASS_NAMES[cls]

            if name not in objects:
                objects.append(name)

            x1, y1, x2, y2 = map(
                int,
                box.xyxy[0]
            )

            color = COLORS[cls]

            cv2.rectangle(
                annotated,
                (x1, y1),
                (x2, y2),
                color,
                2
            )

            confidence = f"{int(conf * 100)}%"

            (w, h), _ = cv2.getTextSize(
                confidence,
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                1
            )

            cv2.putText(
                annotated,
                confidence,
                (x2 - w, y1 - 6),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                1,
                cv2.LINE_AA
            )

        detected = len(objects) > 0

        return detected, objects, annotated
from ultralytics import YOLO

from config import MODEL_PATH


class PersonDetector:

    def __init__(self):
        self.model = YOLO(MODEL_PATH)

    def detect(self, frame, classes):

        results = self.model(
            frame,
            classes=classes,
            verbose=False
        )

        annotated = results[0].plot()

        detected = len(results[0].boxes) > 0

        return detected, annotated
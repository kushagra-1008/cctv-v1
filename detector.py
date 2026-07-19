from ultralytics import YOLO

from config import MODEL_PATH


class PersonDetector:

    def __init__(self):
        self.model = YOLO(MODEL_PATH)

    def detect(self, frame):

        results = self.model(
            frame,
            classes=[0],      # Person only
            verbose=False
        )

        annotated = results[0].plot()

        person_detected = len(results[0].boxes) > 0

        return person_detected, annotated
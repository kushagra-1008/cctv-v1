from ultralytics import YOLO
import cv2
import numpy as np
import torch
from config import (
    MODEL_PATH,
    SHOW_ROI,
    MAIN_GATE_ROI,
    CONFIDENCE_THRESHOLD
)


CLASS_NAMES = {
    0: "person"
}


COLORS = {
    0: (0, 255, 0)
}


class PersonDetector:

    def __init__(self):

        self.model = YOLO(MODEL_PATH)
        device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(device)
        print(f"YOLO running on: {device.upper()}")

    def detect(
        self,
        frame,
        classes,
        show_roi=False
    ):

        results = self.model(
            frame,
            classes=classes,
            conf=CONFIDENCE_THRESHOLD,
            verbose=False
        )

        annotated = frame.copy()

        if SHOW_ROI and show_roi:

            cv2.polylines(
                annotated,
                [np.array(MAIN_GATE_ROI, np.int32)],
                True,
                (0, 0, 255),
                2
            )

        objects = []

        boxes = results[0].boxes

        polygon = np.array(
            MAIN_GATE_ROI,
            np.int32
        )

        for box in boxes:

            cls = int(box.cls[0])
            conf = float(box.conf[0])

            if cls not in CLASS_NAMES:
                continue

            x1, y1, x2, y2 = map(
                int,
                box.xyxy[0]
            )

            box_center = (
                (x1 + x2) // 2,
                (y1 + y2) // 2
            )

            if SHOW_ROI and show_roi:

                inside = cv2.pointPolygonTest(
                    polygon,
                    box_center,
                    False
                )

                if inside < 0:
                    continue

            name = CLASS_NAMES[cls]

            if name not in objects:
                objects.append(name)

            color = COLORS[cls]

            cv2.rectangle(
                annotated,
                (x1, y1),
                (x2, y2),
                color,
                2
            )

            cv2.circle(
                annotated,
                box_center,
                6,
                (0, 0, 255),
                -1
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
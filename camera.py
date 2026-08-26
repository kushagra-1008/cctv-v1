import cv2
import numpy as np
import requests
from requests.auth import HTTPDigestAuth
from logger import logger
from config import USERNAME, PASSWORD, IP


class HikvisionCamera:

    def __init__(self, channel):

        self.channel = channel

        self.url = (
            f"http://{IP}/ISAPI/Streaming/channels/"
            f"{channel}/picture"
        )

        self.session = requests.Session()
        self.session.auth = HTTPDigestAuth(
            USERNAME,
            PASSWORD
        )

    def get_frame(self):

        try:

            response = self.session.get(
                self.url,
                timeout=3
            )

            response.raise_for_status()

            img = np.frombuffer(
                response.content,
                dtype=np.uint8
            )

            frame = cv2.imdecode(
                img,
                cv2.IMREAD_COLOR
            )

            return frame

        except Exception as e:

            logger.error(
                f"Camera {self.channel}: {e}"
            )

            return None
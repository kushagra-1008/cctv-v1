import unittest
from unittest.mock import patch

from security_system import SecuritySystem


class FakeEventSender:
    def __init__(self):
        self.events = []

    def publish(self, frame, include_image, objects=None, detected_at=None):
        self.events.append({
            "include_image": include_image,
            "objects": objects,
            "detected_at": detected_at,
        })
        return True


class SecuritySystemAlertTests(unittest.TestCase):
    def setUp(self):
        self.sender = FakeEventSender()
        self.system = SecuritySystem(self.sender)
        self.system.arm()

    def test_first_alert_is_immediate_photo(self):
        with patch("security_system.time.time", return_value=100.0):
            self.system.process(True, ["person"], object(), "Living Room")

        self.assertEqual(len(self.sender.events), 1)
        self.assertTrue(self.sender.events[0]["include_image"])

    def test_notifications_alternate_every_five_seconds(self):
        for timestamp in (100.0, 105.0, 110.0, 115.0):
            with patch("security_system.time.time", return_value=timestamp):
                self.system.process(True, ["person"], object(), "Living Room")

        self.assertEqual(
            [event["include_image"] for event in self.sender.events],
            [True, False, True, False],
        )

    def test_no_notification_before_five_seconds(self):
        for timestamp in (100.0, 104.9):
            with patch("security_system.time.time", return_value=timestamp):
                self.system.process(True, ["person"], object(), "Living Room")

        self.assertEqual(len(self.sender.events), 1)

    def test_presence_resets_after_thirty_seconds_without_detection(self):
        with patch("security_system.time.time", return_value=100.0):
            self.system.process(True, ["person"], object(), "Living Room")

        with patch("security_system.time.time", return_value=129.9):
            self.system.process(False, [], None, "Living Room")
        self.assertTrue(self.system.person_present)

        with patch("security_system.time.time", return_value=130.1):
            self.system.process(False, [], None, "Living Room")
        self.assertFalse(self.system.person_present)

    def test_disarm_clears_active_presence(self):
        with patch("security_system.time.time", return_value=100.0):
            self.system.process(True, ["person"], object(), "Living Room")

        self.system.disarm()
        self.assertFalse(self.system.person_present)
        self.assertFalse(self.system.is_armed())


if __name__ == "__main__":
    unittest.main()

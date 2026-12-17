import unittest

from ultron.app import app, tv_check, Vision


class SmokeTests(unittest.TestCase):
    def test_tv_check_is_explicitly_unverified(self):
        result = tv_check()
        self.assertIn("reachable", result)
        self.assertFalse(result["protocol_verified"])

    def test_status_and_voice_endpoints_are_registered(self):
        paths = {route.path for route in app.routes}
        self.assertIn("/api/status", paths)
        self.assertIn("/api/chat/history", paths)
        self.assertIn("/api/chat/reset", paths)
        self.assertIn("/api/voice/transcribe", paths)
        self.assertIn("/gestures.js", paths)

    def test_motion_detector_does_not_claim_gesture_recognition(self):
        status = Vision().status()
        self.assertFalse(status["running"])
        self.assertFalse(status["motion_detected"])
        self.assertNotIn("last_gesture", status)


if __name__ == "__main__":
    unittest.main()

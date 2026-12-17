import unittest
from ultron.app import app, tv_check


class SmokeTests(unittest.TestCase):
    def test_tv_check_has_safe_status_fields(self):
        result = tv_check()
        self.assertIn("reachable", result)
        self.assertFalse(result["protocol_verified"])

    def test_voice_endpoint_is_registered_without_loading_whisper(self):
        paths = {route.path for route in app.routes}
        self.assertIn("/api/voice/transcribe", paths)


if __name__ == "__main__":
    unittest.main()

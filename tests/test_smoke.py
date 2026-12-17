import unittest
from ultron.app import tv_check
class SmokeTests(unittest.TestCase):
    def test_tv_check_has_safe_status_fields(self):
        result=tv_check()
        self.assertIn("reachable",result)
        self.assertFalse(result["protocol_verified"])
if __name__=="__main__":unittest.main()

import unittest
import tempfile
import os
from main import scan_content, scan_directory

class TestEnvAudit(unittest.TestCase):

    def test_scan_content_clean(self):
        code = "print('Hello World')\napi_version = 'v1'"
        issues = scan_content(code, "test.py")
        self.assertEqual(len(issues), 0)

    def test_scan_content_empty(self):
        issues = scan_content("", "test.py")
        self.assertEqual(len(issues), 0)

    def test_scan_content_with_secrets(self):
        code = "api_key = 'abcdef1234567890abcdef'\npassword = 'supersecret'"
        issues = scan_content(code, "test.py")
        self.assertEqual(len(issues), 2)
        self.assertEqual(issues[0]["description"], "Potential hardcoded API key")
        self.assertEqual(issues[1]["description"], "Potential hardcoded password")

    def test_scan_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            clean_file = os.path.join(tmpdir, "app.py")
            with open(clean_file, "w", encoding="utf-8") as f:
                f.write("x = 10")
            
            secret_file = os.path.join(tmpdir, "config.py")
            with open(secret_file, "w", encoding="utf-8") as f:
                f.write("api_key = 'super_secret_api_key_here'")

            issues = scan_directory(tmpdir)
            self.assertEqual(len(issues), 1)
            self.assertIn("config.py", issues[0]["file"])

    def test_scan_nonexistent_directory(self):
        issues = scan_directory("/nonexistent/path/that/should/not/exist/12345")
        self.assertEqual(len(issues), 0)

if __name__ == "__main__":
    unittest.main()

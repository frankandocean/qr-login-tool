import unittest
from unittest.mock import MagicMock, patch

from selenium.common.exceptions import TimeoutException

from auto_login import AutoLogin


class AutoLoginTests(unittest.TestCase):
    def setUp(self):
        self.login = AutoLogin()
        self.login.capturer = MagicMock()
        self.login.is_running = True

    def test_wait_for_login_retries_until_indicator_appears(self):
        self.login.capturer.wait_for_element.side_effect = [
            TimeoutException("not yet"),
            TimeoutException("not yet"),
            object(),
        ]
        with patch("auto_login.time.sleep"):
            result = self.login.wait_for_login("//div[@id='user']", timeout=30)
        self.assertTrue(result)
        self.assertEqual(self.login.capturer.wait_for_element.call_count, 3)

    def test_wait_for_login_requires_indicator(self):
        self.assertFalse(self.login.wait_for_login(None, timeout=30))
        self.login.capturer.wait_for_element.assert_not_called()

    def test_wait_for_login_returns_false_after_stop(self):
        def stop_then_timeout(*args, **kwargs):
            self.login.is_running = False
            raise TimeoutException("not yet")

        self.login.capturer.wait_for_element.side_effect = stop_then_timeout
        with patch("auto_login.time.sleep"):
            result = self.login.wait_for_login("//div[@id='user']", timeout=120)
        self.assertFalse(result)
        self.assertEqual(self.login.capturer.wait_for_element.call_count, 1)

    def test_capture_and_scan_qr_returns_first_result(self):
        element, image = object(), object()
        self.login.capturer.find_element_by_xpath.return_value = element
        self.login.capturer.take_screenshot.return_value = image
        self.login.scanner = MagicMock()
        self.login.scanner.scan_from_pil.return_value = [{"data": "qr-payload", "type": "QRCODE"}]

        result = self.login.capture_and_scan_qr("//img[@class='qr']")

        self.assertEqual(result, "qr-payload")
        self.assertEqual(self.login.qr_data, "qr-payload")
        self.login.capturer.find_element_by_xpath.assert_called_once_with("//img[@class='qr']")
        self.login.capturer.take_screenshot.assert_called_once_with(element)
        self.login.scanner.scan_from_pil.assert_called_once_with(image)

    def test_capture_and_scan_qr_without_selector_uses_page_screenshot(self):
        image = object()
        self.login.capturer.take_screenshot.return_value = image
        self.login.scanner = MagicMock()
        self.login.scanner.scan_from_pil.return_value = []

        self.assertIsNone(self.login.capture_and_scan_qr())
        self.login.capturer.take_screenshot.assert_called_once_with()
        self.login.capturer.find_element_by_xpath.assert_not_called()

    def test_capture_without_started_browser_returns_none(self):
        login = AutoLogin()
        self.assertIsNone(login.capture_and_scan_qr())

    def test_stop_closes_browser_and_clears_capturer(self):
        capturer = self.login.capturer
        self.login.stop()
        self.assertFalse(self.login.is_running)
        self.assertIsNone(self.login.capturer)
        capturer.close.assert_called_once_with()

        self.login.stop()
        capturer.close.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()

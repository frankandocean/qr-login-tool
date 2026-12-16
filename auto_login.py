from web_capturer import WebCapturer
from qr_scanner import QRScanner
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
import time

class AutoLogin:
    def __init__(self):
        self.capturer = None
        self.scanner = QRScanner()
        self.is_running = False
        self.qr_data = None
    
    def start(self, url, qr_selector=None, headless=False):
        self.capturer = WebCapturer(headless=headless)
        self.capturer.navigate(url)
        self.is_running = True
        return self.capturer
    
    def capture_and_scan_qr(self, qr_selector=None):
        if not self.capturer:
            return None
        
        try:
            if qr_selector:
                element = self.capturer.find_element_by_xpath(qr_selector)
                img = self.capturer.take_screenshot(element)
            else:
                img = self.capturer.take_screenshot()
            
            results = self.scanner.scan_from_pil(img)
            if results:
                self.qr_data = results[0]['data']
                return self.qr_data
            return None
        except Exception as e:
            print(f"捕获或扫描二维码失败: {e}")
            return None
    
    def monitor_qr(self, interval=2, timeout=60, qr_selector=None):
        start_time = time.time()
        while self.is_running and (time.time() - start_time) < timeout:
            qr_data = self.capture_and_scan_qr(qr_selector)
            if qr_data:
                return qr_data
            time.sleep(interval)
        return None
    
    def wait_for_login(self, success_indicator=None, timeout=120):
        if not success_indicator or not self.capturer:
            return False
        start_time = time.time()
        while self.is_running and (time.time() - start_time) < timeout:
            try:
                self.capturer.wait_for_element(By.XPATH, success_indicator, timeout=1)
                return True
            except TimeoutException:
                # 登录尚未完成是正常状态，继续轮询直到超时或用户停止。
                pass
            time.sleep(1)
        return False
    
    def stop(self):
        self.is_running = False
        if self.capturer:
            self.capturer.close()
            self.capturer = None

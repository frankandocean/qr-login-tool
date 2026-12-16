import cv2
import numpy as np
from pyzbar.pyzbar import decode
from PIL import Image
import io

class QRScanner:
    def __init__(self):
        pass
    
    def scan_from_image(self, image_path):
        img = cv2.imread(image_path)
        return self._scan(img)
    
    def scan_from_pil(self, pil_image):
        img = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        return self._scan(img)
    
    def scan_from_bytes(self, image_bytes):
        img_array = np.frombuffer(image_bytes, dtype=np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        return self._scan(img)
    
    def _scan(self, img):
        try:
            barcodes = decode(img)
            results = []
            for barcode in barcodes:
                barcode_data = barcode.data.decode('utf-8')
                barcode_type = barcode.type
                results.append({
                    'data': barcode_data,
                    'type': barcode_type,
                    'rect': barcode.rect
                })
            return results
        except Exception as e:
            print(f"二维码识别失败: {e}")
            return []
    
    def find_qr_regions(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        return contours

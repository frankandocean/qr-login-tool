from auto_login import AutoLogin
import time

def example_usage():
    login = AutoLogin()
    
    try:
        print("启动浏览器...")
        capturer = login.start("https://example.com/login", headless=False)
        
        print("等待页面加载...")
        time.sleep(3)
        
        print("扫描二维码...")
        qr_data = login.capture_and_scan_qr(qr_selector="//img[@class='qr-code']")
        
        if qr_data:
            print(f"二维码内容: {qr_data}")
            
            print("等待登录...")
            success = login.wait_for_login(success_indicator="//div[@class='user-info']", timeout=120)
            
            if success:
                print("登录成功!")
            else:
                print("登录超时")
        else:
            print("未识别到二维码")
            
    except Exception as e:
        print(f"发生错误: {e}")
    finally:
        login.stop()

if __name__ == "__main__":
    example_usage()

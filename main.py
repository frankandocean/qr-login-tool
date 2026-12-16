import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from auto_login import AutoLogin
import threading
import time

class QRLoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("网页二维码抓取与识别工具")
        self.root.geometry("800x600")
        
        self.auto_login = AutoLogin()
        self.is_monitoring = False
        
        self._create_widgets()
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        ttk.Label(main_frame, text="目标网址:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.url_entry = ttk.Entry(main_frame, width=60)
        self.url_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        
        ttk.Label(main_frame, text="二维码XPath选择器 (可选):").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.qr_selector_entry = ttk.Entry(main_frame, width=60)
        self.qr_selector_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        
        ttk.Label(main_frame, text="登录成功指示器XPath (监控时填):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.success_indicator_entry = ttk.Entry(main_frame, width=60)
        self.success_indicator_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        self.start_btn = ttk.Button(button_frame, text="启动浏览器", command=self.start_browser)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.scan_btn = ttk.Button(button_frame, text="扫描二维码", command=self.scan_qr, state=tk.DISABLED)
        self.scan_btn.pack(side=tk.LEFT, padx=5)
        
        self.monitor_btn = ttk.Button(button_frame, text="开始监控", command=self.toggle_monitor, state=tk.DISABLED)
        self.monitor_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = ttk.Button(button_frame, text="停止", command=self.stop_all, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(main_frame, text="扫描结果:").grid(row=4, column=0, sticky=tk.NW, pady=5)
        self.result_text = scrolledtext.ScrolledText(main_frame, width=70, height=15)
        self.result_text.grid(row=4, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5, padx=5)
        
        main_frame.rowconfigure(4, weight=1)
    
    def log(self, message):
        timestamp = time.strftime("%H:%M:%S")
        line = f"[{timestamp}] {message}\n"
        # 监控线程也会写日志，统一通过 after 回到 Tk 主线程更新界面
        self.root.after(0, lambda: self._append_log(line))

    def _append_log(self, line):
        self.result_text.insert(tk.END, line)
        self.result_text.see(tk.END)
    
    def start_browser(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showerror("错误", "请输入目标网址")
            return
        
        try:
            self.log("正在启动浏览器...")
            self.auto_login.start(url, headless=False)
            self.log(f"已导航到: {url}")
            
            self.start_btn.config(state=tk.DISABLED)
            self.scan_btn.config(state=tk.NORMAL)
            self.monitor_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.NORMAL)
        except Exception as e:
            messagebox.showerror("错误", f"启动浏览器失败: {str(e)}")
            self.log(f"错误: {str(e)}")
    
    def scan_qr(self):
        qr_selector = self.qr_selector_entry.get().strip() or None
        
        try:
            self.log("正在扫描二维码...")
            qr_data = self.auto_login.capture_and_scan_qr(qr_selector)
            
            if qr_data:
                self.log(f"✓ 二维码内容: {qr_data}")
                messagebox.showinfo("成功", f"二维码识别成功!\n\n内容: {qr_data}")
            else:
                self.log("未识别到二维码")
                messagebox.showwarning("提示", "未识别到二维码")
        except Exception as e:
            messagebox.showerror("错误", f"扫描失败: {str(e)}")
            self.log(f"错误: {str(e)}")
    
    def toggle_monitor(self):
        if not self.is_monitoring:
            self.start_monitor()
        else:
            self.stop_monitor()
    
    def start_monitor(self):
        self.is_monitoring = True
        self.auto_login.is_running = True
        self.monitor_btn.config(text="停止监控")
        qr_selector = self.qr_selector_entry.get().strip() or None
        success_indicator = self.success_indicator_entry.get().strip() or None
        thread = threading.Thread(
            target=self._monitor_loop,
            args=(qr_selector, success_indicator),
            daemon=True,
        )
        thread.start()
    
    def _monitor_loop(self, qr_selector, success_indicator):
        self.log("开始监控二维码...")
        try:
            qr_data = self.auto_login.monitor_qr(interval=2, timeout=300, qr_selector=qr_selector)
            
            if qr_data:
                self.log(f"✓ 识别到二维码: {qr_data}")
                if success_indicator:
                    self.log("等待用户扫码登录...")
                    login_success = self.auto_login.wait_for_login(
                        success_indicator=success_indicator, timeout=120
                    )
                    if login_success:
                        self.log("✓ 登录成功!")
                        self.root.after(0, lambda: messagebox.showinfo("成功", "登录成功!"))
                    else:
                        self.log("登录等待超时或已停止")
                else:
                    self.log("未填写登录成功指示器，无法确认登录状态")
            else:
                self.log("监控超时或已停止，未识别到二维码")
        except Exception as exc:
            self.log(f"监控出错: {exc}")
        finally:
            self.is_monitoring = False
            self.root.after(0, lambda: self.monitor_btn.config(text="开始监控"))
    
    def stop_monitor(self):
        self.is_monitoring = False
        self.auto_login.is_running = False
        self.monitor_btn.config(text="开始监控")
        self.log("已停止监控")
    
    def stop_all(self):
        self.is_monitoring = False
        self.auto_login.stop()
        
        self.start_btn.config(state=tk.NORMAL)
        self.scan_btn.config(state=tk.DISABLED)
        self.monitor_btn.config(state=tk.DISABLED, text="开始监控")
        self.stop_btn.config(state=tk.DISABLED)
        
        self.log("已停止并关闭浏览器")

def main():
    root = tk.Tk()
    app = QRLoginApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()

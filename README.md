# 网页二维码抓取与识别工具

打开目标网页，截取页面或指定元素的二维码，识别二维码内容，并可选等待登录成功指示器出现。

> 它只负责**抓取和识别二维码载荷**，不会模拟手机扫码，也不会代替你完成登录；二维码内容可能等同于临时登录凭证，请不要把日志或截图发给不可信的人。

## 功能特点

- 自动打开 Chrome 并导航到目标网页
- 截取整个页面，或按 XPath 截取指定二维码元素
- 识别二维码内容并持续监控二维码变化
- 填写登录成功指示器后，轮询等待该元素出现
- 提供 Tkinter 图形界面和可复用的 `AutoLogin` 类

## 安装依赖

需要本机已安装 Chrome。Selenium 4.6+ 自带 Selenium Manager，首次启动会自动匹配并下载 ChromeDriver，无需 `webdriver-manager`。

```bash
pip install -r requirements.txt
```

Windows 也可以运行 `install.bat` 或 `install.ps1`。

## 使用方法

### 图形界面

```bash
python main.py
```

1. 输入目标网址
2. （单次扫描可留空）需要按元素截图时填写二维码元素的 XPath
3. （使用“开始监控”并希望确认登录结果时必填）填写登录成功后才出现的元素 XPath
4. 点击“启动浏览器”
5. 点击“扫描二维码”进行单次扫描，或点击“开始监控”

### 代码方式

```python
from auto_login import AutoLogin

login = AutoLogin()
try:
    login.start("https://example.com/login", headless=False)
    qr_data = login.capture_and_scan_qr(qr_selector="//img[@class='qr-code']")
    if qr_data:
        print("二维码内容:", qr_data)
        success = login.wait_for_login(
            success_indicator="//div[@class='user-profile']",
            timeout=120,
        )
        print("登录成功" if success else "未确认登录成功/超时")
finally:
    login.stop()
```

## 文件说明

- `main.py`：Tkinter 图形界面
- `auto_login.py`：打开页面、截图识别、监控与等待登录的流程控制
- `web_capturer.py`：Selenium Chrome 封装（导航、等待元素、截图、关闭）
- `qr_scanner.py`：基于 OpenCV + pyzbar 的二维码识别
- `example.py`：代码调用示例
- `tests/test_auto_login.py`：不依赖浏览器的流程单元测试

## 测试

```bash
python -m unittest discover -s tests -v
```

## 如何获取 XPath 选择器

1. 在 Chrome 中打开目标网页
2. 右键点击二维码图片 → “检查”
3. 在开发者工具中右键点击选中的元素 → Copy → Copy XPath

## 注意事项

- 部分网站有反爬虫或风控机制，自动化打开页面可能触发验证
- 请遵守目标网站的使用条款，只在你自己的账号和授权页面上使用
- 代码按 XPath 等待元素，网站改版后需要更新选择器

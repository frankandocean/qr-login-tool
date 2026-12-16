# 网页二维码自动扫码登录工具

这是一个可以自动抓取网页二维码并识别的工具，支持图形界面和命令行两种使用方式。

## 功能特点

- 自动打开浏览器并导航到目标网页
- 截取网页或指定元素的二维码
- 自动识别二维码内容
- 持续监控二维码变化
- 等待扫码登录完成
- 友好的图形界面

## 安装依赖

### Windows 用户

1. 双击运行 `install.bat`（推荐）
2. 或者在 PowerShell 中运行 `install.ps1`
3. 或者手动执行以下命令：

```bash
# 使用清华镜像源（推荐国内用户）
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或者使用阿里云镜像
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/

# 或者使用豆瓣镜像
pip install -r requirements.txt -i https://pypi.douban.com/simple/
```

### Linux/Mac 用户

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 使用方法

### 1. 图形界面方式

运行主程序：

```bash
python main.py
```

操作步骤：
1. 输入目标网址
2. (可选) 输入二维码元素的XPath选择器
3. (可选) 输入登录成功指示器的XPath选择器
4. 点击"启动浏览器"
5. 点击"扫描二维码"进行单次扫描，或点击"开始监控"自动监控

### 2. 代码方式

参考 `example.py` 文件：

```python
from auto_login import AutoLogin

login = AutoLogin()

# 启动浏览器
login.start("https://your-website.com/login", headless=False)

# 扫描二维码
qr_data = login.capture_and_scan_qr(qr_selector="//img[@class='qr-code']")

# 等待登录成功
success = login.wait_for_login(success_indicator="//div[@class='user-profile']")

# 关闭浏览器
login.stop()
```

## 文件说明

- `main.py` - 图形界面主程序
- `auto_login.py` - 自动登录核心逻辑
- `web_capturer.py` - 网页控制和截图模块
- `qr_scanner.py` - 二维码识别模块
- `example.py` - 使用示例
- `requirements.txt` - 依赖包列表

## 如何获取XPath选择器

1. 在浏览器中打开目标网页
2. 右键点击二维码图片
3. 选择"检查"或"审查元素"
4. 在开发者工具中右键点击选中的元素
5. 选择 Copy -> Copy XPath

## 注意事项

- 需要安装 Chrome 浏览器
- 首次运行会自动下载 ChromeDriver
- 部分网站可能有反爬虫机制
- 请遵守目标网站的使用条款

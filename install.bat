@echo off
echo 正在安装网页二维码自动扫码登录工具依赖...
echo.
echo 使用清华镜像源安装...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
echo.
echo 如果上面的命令失败，可以尝试使用阿里云镜像：
echo pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
echo.
echo 或者使用豆瓣镜像：
echo pip install -r requirements.txt -i https://pypi.douban.com/simple/
echo.
echo 安装完成后，运行：
echo python main.py
pause

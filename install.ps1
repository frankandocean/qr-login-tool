Write-Host "正在安装网页二维码自动扫码登录工具依赖..." -ForegroundColor Green
Write-Host ""

Write-Host "使用清华镜像源安装..." -ForegroundColor Yellow
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

Write-Host ""
Write-Host "如果上面的命令失败，可以尝试使用阿里云镜像：" -ForegroundColor Cyan
Write-Host "pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/"
Write-Host ""
Write-Host "或者使用豆瓣镜像：" -ForegroundColor Cyan
Write-Host "pip install -r requirements.txt -i https://pypi.douban.com/simple/"
Write-Host ""
Write-Host "安装完成后，运行：" -ForegroundColor Green
Write-Host "python main.py"
Read-Host "按回车键退出"

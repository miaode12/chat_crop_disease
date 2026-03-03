@echo off
REM 农作物病虫害问答系统 - Windows启动脚本

REM 激活虚拟环境
call .venv\Scripts\activate.bat

REM 安装依赖 (第一次运行时)
REM pip install -r requirements.txt

REM 启动服务
uvicorn main:app --reload --host 0.0.0.0 --port 8000

pause

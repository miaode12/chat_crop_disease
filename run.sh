#!/bin/bash
# 农作物病虫害问答系统 - Linux/Mac启动脚本

# 激活虚拟环境
source venv/bin/activate

# 安装依赖 (第一次运行时)
# pip install -r requirements.txt

# 启动服务
uvicorn main:app --reload --host 0.0.0.0 --port 8000

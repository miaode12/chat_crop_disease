# 农作物病虫害问答系统 - 系统架构文档

## 系统概述

这是一个完整的农作物病虫害Q&A系统，支持三种输入方式：
- **纯文本**：直接输入问题
- **纯图像**：上传作物病虫害照片
- **文本+图像**：文本描述 + 照片结合

## 完整处理流程

### 1. 纯文本处理流程
```
用户文本 → 提示词优化器 → LLM(DouBao) → 回答
```

### 2. 纯图像处理流程
```
用户图像 → YOLO检测 → 提示词优化器 → LLM(DouBao) → 回答
```

### 3. 文本+图像处理流程
```
用户图像+文本 → YOLO检测 → 合并结果 → 提示词优化器 → LLM(DouBao) → 回答
```

## 系统架构

```
backend/
├── main.py                      # FastAPI应用入口
├── routers/
│   ├── upload.py               # 文件上传API
│   ├── llm.py                  # LLM管理API
│   └── qa.py                   # 问答API (新增)
├── schemas/
│   └── llm.py                  # 数据模型 (已扩展)
├── core/
│   └── llm/
│       ├── llm_base.py         # LLM基类
│       ├── llmregister.py      # LLM注册表
│       ├── prompt_optimizer.py # 提示词优化器 (新增)
│       ├── processing_pipeline.py  # 处理管道 (新增)
│       ├── llm_clients/
│       │   └── doubao.py       # DouBao客户端
│       └── config/
│           └── doubao_config.py # DouBao配置
├── YOLO/
│   └── yolo_detector.py        # YOLO检测器 (新增)
└── data/
    ├── texts/                  # 保存上传的文本
    └── images/                 # 保存上传的图像
```

## API使用指南

### 1. 注册LLM（必须首先执行）

```bash
POST /llm/register
Content-Type: application/json

{
    "api_key": "{{DOUBAO_API_KEY}}",
    "api_url": "https://ark.cn-beijing.volces.com/api/v3/chat/completions",
    "model": "doubao-1-5-pro-32k-250115"
}

# 返回: {"llm_id": "xxx-xxx-xxx"}
```

### 2. 上传文件

```bash
POST /api/upload
Content-Type: multipart/form-data

- text: "我的作物叶子上有黄色斑点" (可选)
- images: [file1.jpg, file2.png] (可选)

# 返回: {"request_id": "xxx-xxx-xxx", "text_saved": true, "images_saved": [...]}
```

### 3. 纯文本问答

```bash
POST /qa/text
Content-Type: application/json

{
    "llm_id": "从/llm/register获得",
    "text": "我的番茄叶子上出现了白色粉末状物质，请问这是什么病害？"
}

# 返回:
{
    "input_type": "text_only",
    "optimized_prompt": "...",
    "response": "这是番茄白粉病...",
    "success": true
}
```

### 4. 纯图像问答

```bash
POST /qa/image
Content-Type: application/json

{
    "llm_id": "从/llm/register获得",
    "request_id": "从/api/upload获得"
}

# 返回:
{
    "input_type": "image_only",
    "request_id": "xxx-xxx-xxx",
    "yolo_results": [{...}],
    "optimized_prompt": "...",
    "response": "YOLO检测到了...",
    "success": true
}
```

### 5. 文本+图像问答

```bash
POST /qa/text-and-images
Content-Type: application/json

{
    "llm_id": "从/llm/register获得",
    "text": "我的玉米叶子出现了这样的问题",
    "request_id": "从/api/upload获得"
}

# 返回:
{
    "input_type": "text_and_images",
    "request_id": "xxx-xxx-xxx",
    "yolo_results": [{...}],
    "optimized_prompt": "...",
    "response": "根据图像和文字描述...",
    "success": true
}
```

## 模块详解

### 提示词优化器 (`core/llm/prompt_optimizer.py`)

将用户输入优化成高质量的提示词，增强LLM的理解和回答质量。

**功能**：
- `optimize_text_only()`: 优化纯文本
- `optimize_text_with_image()`: 优化文本+图像组合
- `optimize_image_only()`: 优化纯图像
- `build_messages()`: 构建OpenAI格式的messages

### YOLO检测器 (`YOLO/yolo_detector.py`)

使用YOLOv8进行病虫害检测。

**功能**：
- `detect()`: 检测图像中的病虫害
- 返回检测类别、置信度、边界框和摘要

### 处理管道 (`core/llm/processing_pipeline.py`)

串联YOLO、提示词优化和LLM的完整流程。

**功能**：
- `process_text_only()`: 处理纯文本
- `process_image_only()`: 处理纯图像
- `process_text_and_images()`: 处理文本+图像

## 安装依赖

```bash
# 基础依赖
pip install fastapi uvicorn starlette pydantic requests

# YOLO检测需要
pip install ultralytics torch torchvision

# 可选: pillow用于图像处理
pip install pillow
```

## 环境变量配置

建议使用环境变量而非硬编码API Key：

```bash
# .env 文件
DOUBAO_API_KEY=your-api-key
DOUBAO_API_URL=https://ark.cn-beijing.volces.com/api/v3/chat/completions
DOUBAO_MODEL=doubao-1-5-pro-32k-250115
```

## 启动服务

```bash
# 开发模式
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 生产模式
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

访问API文档: http://localhost:8000/docs

## 注意事项

1. **API Key安全**: 不要将真实API Key提交到Git
2. **YOLO模型**: 首次使用会下载模型文件（约100MB+）
3. **文件存储**: 上传的文件存储在`data/`目录
4. **临时文件**: 建议定期清理过期的上传文件
5. **超时设置**: 图像检测可能需要较长时间，建议设置足够的超时

## 故障排除

### YOLO模型下载失败
```bash
# 手动下载模型
yolo detect predict model=yolov8n.pt source=test.jpg
```

### 模块导入错误
确保项目根目录在Python路径中：
```bash
# Windows PowerShell
$env:PYTHONPATH += ";E:\crop_disease_pest\backend"

# Linux/Mac
export PYTHONPATH="${PYTHONPATH}:E:\crop_disease_pest\backend"
```

### API Key过期
重新调用 `/llm/register` 使用新的API Key

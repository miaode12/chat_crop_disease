<<<<<<< HEAD
# 🌾 农作物病虫害智能问答系统 - 完整实现

## 📌 项目总览

这是一个基于 FastAPI + YOLO + 大模型 的农作物病虫害诊断系统。支持（纯文本、纯图像、文本+图像）三种输入方式，实现从图像识别→提示词优化→智能诊断的完整处理流程。

---

## 🎯 核心功能

### ✅ 已实现的完整处理流程

#### 1️⃣ 纯文本问答
```
用户输入问题 
  ↓ 提示词优化器 
  ↓ LLM (DouBao) 
  → 返回诊断结果
```

**应用场景**：农民描述症状，获取初步诊断

---

#### 2️⃣ 纯图像问答
```
用户上传图像 
  ↓ YOLO检测 (识别病虫害类别、位置、置信度)
  ↓ 提示词优化器 (基于检测结果优化)
  ↓ LLM (DouBao)
  → 返回详细诊断和防治方案
```

**应用场景**：农民拍照，系统自动识别病虫害

---

#### 3️⃣ 文本+图像问答 ⭐ **最推荐**
```
用户上传图像 + 输入文本描述
  ↓ YOLO检测 (图像识别)
  ↓ 合并 (YOLO结果 + 用户文本)
  ↓ 提示词优化器 (综合优化)
  ↓ LLM (DouBao)
  → 返回最准确的诊断和防治建议
```

**应用场景**：农民上传照片+补充环境信息（天气、浇水情况等），获得最佳诊断

---

## 📁 项目结构

```
backend/
├── 📄 main.py                          # FastAPI主应用 ✅ 已更新（添加llm和qa路由）
│
├── 🗂️ routers/
│   ├── 📄 upload.py                    # 文件上传接口
│   ├── 📄 llm.py                       # LLM管理接口
│   └── 📄 qa.py                        # 问答接口 ✅ 新增
│
├── 🗂️ schemas/
│   └── 📄 llm.py                       # 数据模型 ✅ 已扩展
│
├── 🗂️ core/llm/
│   ├── 📄 llm_base.py                  # LLM基类
│   ├── 📄 llmregister.py               # LLM注册表
│   ├── 📄 prompt_optimizer.py          # 提示词优化器 ✅ 新增
│   ├── 📄 processing_pipeline.py       # 处理管道 ✅ 新增
│   ├── 📄 llm_clients/
│   │   └── doubao.py                   # DouBao LLM客户端
│   └── 📄 config/
│       └── doubao_config.py            # DouBao配置
│
├── 🤖 YOLO/
│   ├── 📄 __init__.py                  # ✅ 新增
│   └── 📄 yolo_detector.py             # YOLO检测器 ✅ 新增
│
├── 📂 data/
│   ├── images/                         # 存储上传的图像
│   └── texts/                          # 存储上传的文本
│
├── 📋 依赖配置
│   ├── 📄 requirements.txt              # Python依赖 ✅ 新增
│   └── 📄 .env.template                # 环境变量模板 ✅ 新增
│
├── 🚀 启动脚本
│   ├── 📄 run.bat                      # Windows启动脚本 ✅ 新增
│   └── 📄 run.sh                       # Linux/Mac启动脚本 ✅ 新增
│
└── 📖 文档
    ├── 📄 ARCHITECTURE.md              # 系统架构文档 ✅ 新增
    ├── 📄 test_api.http                # API测试示例 ✅ 新增
    └── 📄 README.md                    # 本文件 ✅ 新增
```

---

## 🔧 新增核心模块详解

### 1. 提示词优化器 (`core/llm/prompt_optimizer.py`)

**功能**：将用户输入转化为高质量的诊断提示词

```python
optimizer = get_optimizer()

# 纯文本优化
optimized = optimizer.optimize_text_only("我的番茄叶子有白粉")

# 图像+文本优化
optimized = optimizer.optimize_text_with_image(
    user_text="最近几天下雨了",
    yolo_summary="检测到白粉病..."
)

# 构建LLM格式
messages = optimizer.build_messages(optimized)
```

**优化效果**：
- ✅ 结构化输入信息
- ✅ 增加诊断上下文
- ✅ 提高LLM回答准确度

---

### 2. YOLO检测器 (`YOLO/yolo_detector.py`)

**功能**：识别图像中的病虫害

```python
detector = get_detector()

result = detector.detect("path/to/image.jpg")
# 返回:
# {
#     "success": True,
#     "detections": [
#         {
#             "class": "rust_disease",
#             "confidence": 0.95,
#             "bbox": [100, 50, 250, 200]
#         }
#     ],
#     "summary": "检测到以下病虫害: 锈病(1个)。最可能的病虫害是锈病(置信度: 95%)"
# }
```

**支持检测**：
- 各类植物病害（白粉病、锈病、叶斑病等）
- 虫害（蚜虫、螨虫、粘虫等）

---

### 3. 处理管道 (`core/llm/processing_pipeline.py`)

**功能**：串联所有模块，实现完整处理流程

```python
pipeline = ProcessingPipeline(llm_id)

# 纯文本
result = pipeline.process_text_only("我的作物有问题")

# 纯图像
result = pipeline.process_image_only("path/to/image.jpg")

# 文本+图像  
result = pipeline.process_text_and_images(
    "问题描述",
    ["image1.jpg", "image2.jpg"]
)
```

---

## 🚀 快速开始

### 1️⃣ 环境准备

```bash
# 进入项目目录
cd backend

# 激活虚拟环境 (Windows)
.venv\Scripts\activate

# 激活虚拟环境 (Linux/Mac)
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2️⃣ 配置API Key

```bash
# 复制模板文件
copy .env.template .env

# 编辑 .env，填入真实的DouBao API Key
# DOUBAO_API_KEY=your-api-key-here
```

### 3️⃣ 启动服务

**Windows**:
```bash
.\run.bat
```

**Linux/Mac**:
```bash
chmod +x run.sh
./run.sh
```

或者直接使用：
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4️⃣ 访问API

打开浏览器访问 **http://localhost:8000/docs** 查看交互式文档

---

## 📡 API 使用指南

### 步骤1️⃣ 注册LLM

```bash
curl -X POST "http://localhost:8000/llm/register" \
  -H "Content-Type: application/json" \
  -d '{
    "api_key": "{{DOUBAO_API_KEY}}",
    "api_url": "https://ark.cn-beijing.volces.com/api/v3/chat/completions",
    "model": "doubao-1-5-pro-32k-250115"
  }'

# 响应: {"llm_id": "550e8400-e29b-41d4-a716-446655440000"}
# 记录这个llm_id，后续所有请求都需要它
```

---

### 步骤2️⃣ 选择处理方式

#### 🔹 方式A: 纯文本问答

```bash
curl -X POST "http://localhost:8000/qa/text" \
  -H "Content-Type: application/json" \
  -d '{
    "llm_id": "550e8400-e29b-41d4-a716-446655440000",
    "text": "我的番茄叶子上有白色粉末，这是什么病？"
  }'

# 响应包含: 优化后的提示词、LLM回答
```

---

#### 🔹 方式B: 先上传文件

```bash
# 使用curl上传图像和文本
curl -X POST "http://localhost:8000/api/upload" \
  -F "text=我的玉米叶子有这些症状" \
  -F "images=@path/to/image.jpg"

# 响应: {"request_id": "550e8400-e29b-41d4-a716-446655440000", ...}
# 记录request_id
```

---

#### 🔹 方式B1: 纯图像问答

```bash
curl -X POST "http://localhost:8000/qa/image" \
  -H "Content-Type: application/json" \
  -d '{
    "llm_id": "550e8400-e29b-41d4-a716-446655440000",
    "request_id": "550e8400-e29b-41d4-a716-446655440000"
  }'

# 响应包含: YOLO检测结果、优化提示词、LLM回答
```

---

#### 🔹 方式B2: 文本+图像问答 ⭐

```bash
curl -X POST "http://localhost:8000/qa/text-and-images" \
  -H "Content-Type: application/json" \
  -d '{
    "llm_id": "550e8400-e29b-41d4-a716-446655440000",
    "text": "最近下雨比较多，还有这样的症状",
    "request_id": "550e8400-e29b-41d4-a716-446655440000"
  }'

# 响应包含: YOLO检测结果、优化提示词、综合诊断
```

---

## 📊 返回数据示例

### 文本+图像问答的完整响应

```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "input_type": "text_and_images",
  "yolo_results": [
    {
      "success": true,
      "detections": [
        {
          "class_name": "powdery_mildew",
          "confidence": 0.92,
          "bbox": [100.5, 50.3, 250.8, 200.2]
        }
      ],
      "summary": "检测到以下病虫害: 白粉病(1个)。最可能的病虫害是白粉病(置信度: 92%)"
    }
  ],
  "optimized_prompt": "请根据以下信息，诊断农作物病虫害:\n\nYOLO图像分析结果:\n检测到以下病虫害: 白粉病...\n\n用户补充描述:\n最近下雨比较多，还有这样的症状\n\n请结合图像识别...",
  "response": "根据YOLO图像识别和您的描述，您的番茄患有白粉病。这是一种真菌病害，在高湿度环境下容易发生...[详细诊断和防治建议]",
  "success": true
}
```

---

## ⚙️ 系统工作流程

```
┌─────────────────────────────────────────────────────────────┐
│                    用户输入                                  │
│  (纯文本 / 纯图像 / 文本+图像)                              │
└──────────────────────┬──────────────────────────────────────┘
                       │
         ┌─────────────┼─────────────┐
         │             │             │
    ┌────▼────┐  ┌────▼────┐  ┌────▼────┐
    │ 纯文本   │  │ 纯图像   │  │文本+图像│
    └────┬────┘  └────┬────┘  └────┬────┘
         │        ┌───┘│└───┐      │
         │        │   ▼   │      │
         │        │ YOLO检测      │
         │        │ (识别病虫害)   │
         │        └───┬───┘      │
         │            │          │
         └────┬───────┴──────┬──┘
              │ 提示词优化器 │
              │ 整合信息     │
              └──────┬───────┘
                     │
                ┌────▼────────┐
                │ 调用LLMAPi   │
                │ (DouBao)     │
                └────┬────────┘
                     │
                ┌────▼──────────────┐
                │ 返回诊断结果       │
                │ - YOLO检测(如有)   │
                │ - 优化后的提示词   │
                │ - LLM诊断建议      │
                └───────────────────┘
```

---

## 🐛 故障排除

### 问题1: YOLO模型下载失败

```bash
# 解决方案
pip install --upgrade ultralytics
# 或手动下载模型
yolo detect predict model=yolov8n.pt source=test.jpg
```

### 问题2: 模块导入错误

```bash
# Windows PowerShell
$env:PYTHONPATH += ";E:\crop_disease_pest\backend"

# 然后重新启动Python
```

### 问题3: YOLO检测速度慢

```python
# 使用更小的模型 (修改 yolo_detector.py)
# 从 yolov8n.pt 改为 yolov8n.pt (nano模型最快)
# 或使用 yolov8s.pt (small, 精度更高但稍慢)
```

---

## 📈 性能优化建议

| 场景 | 优化方案 |
|------|---------|
| 实时检测 | 使用 yolov8n.pt (Nano模型) |
| 高精度需求 | 使用 yolov8m.pt 或 yolov8l.pt |
| 大批量处理 | 添加消息队列 (如Celery + Redis) |
| 并发用户多 | 增加uvicorn workers: `--workers 4` |

---

## 🔐 安全建议

- ✅ 使用环境变量存储API Key，不要硬编码
- ✅ 定期清理过期的上传文件
- ✅ 限制单个文件大小和并发请求数
- ✅ 生产环境使用HTTPS

---

## 📚 更多信息

详见：
- [ARCHITECTURE.md](ARCHITECTURE.md) - 详细架构说明
- [test_api.http](test_api.http) - API测试示例
- [requirements.txt](requirements.txt) - 完整依赖列表

---

## 🎓 示例工作流

### 真实场景：农民发现玉米疑似患病

1. **拍照上传**
   ```
   farmer_phone → 上传照片 + 描述(天气、浇水情况等) → /api/upload
   记录: request_id = "abc-123"
   ```

2. **发起诊断**
   ```
   POST /qa/text-and-images
   {
       "llm_id": "llm-001",
       "text": "最近连续下雨3天，叶子上出现了这些色斑",
       "request_id": "abc-123"
   }
   ```

3. **系统处理**
   ```
   ① YOLO检测: "检测到叶斑病，置信度89%"
   ② 提示词优化: 整合YOLO结果 + 天气信息
   ③ LLM诊断: "根据症状和无雨天气，这是玉米叶斑病...
                建议: 喷洒杀菌剂ABC,　注意通风..."
   ```

4. **获得结果**
   ```json
   {
       "yolo_results": [...],
       "response": "详细的诊断和防治方案"
   }
   ```

---

## 🙏 致谢

- **FastAPI** - 高性能Web框架
- **YOLOv8** - 实时目标检测
- **DouBao** - 强大的大语言模型
- **Ultralytics** - YOLO实现

---

## 📄 许可证

MIT License - 可自由使用和修改

---

**最后更新**: 2026年2月23日
**版本**: 1.0 - 完整系统实现
=======
# backend
>>>>>>> db5d93ad6ca84f0d72a823c42faeab042090910e

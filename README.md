# TC-LLM 智能测试用例生成器

## 项目简介

TC-LLM (Test Case - Large Language Model) 是一个基于大语言模型（LLM）的智能测试辅助工具。它能够自动分析软件需求文档（支持 PDF、Markdown 等格式），理解包含 UI 截图的多模态内容，并生成详细的测试用例。

本项目利用了阿里云通义千问 (Qwen-VL) 的视觉理解能力，不仅能生成文字步骤，还能在 UI 截图上精准标记操作位置（Bounding Box），并提供预期结果的参考截图。

## 核心功能

*   **多模态需求分析**: 支持上传包含文本和 UI 截图的 PDF/Markdown 需求文档。
*   **智能测试用例生成**: 自动生成包含前置条件、测试步骤、预期结果的结构化测试用例。
*   **视觉定位 (Visual Grounding)**: 在测试步骤中自动识别 UI 元素，并在截图中绘制红框标记操作位置。
*   **图文对照**: 测试用例卡片中包含操作指引图（Pre-condition/Steps）和预期结果参考图（Expected Result）。
*   **实时进度追踪**: 提供详细的生成进度条，实时反馈解析、分析、生成等阶段的状态。

## 技术栈

*   **后端**: Python 3.10+, FastAPI
*   **AI 模型**: DashScope API (Qwen-VL-Plus/Max)
*   **PDF 处理**: PyPDF, ReportLab (用于生成示例需求)
*   **前端**:原生 HTML5, CSS3, Vanilla JavaScript
*   **工具**: html2image (用于生成高保真 UI Mockup)

## 环境准备

1.  **Python 环境**: 建议使用 Conda 创建虚拟环境。
    ```bash
    conda create -n tc-llm python=3.10
    conda activate tc-llm
    ```

2.  **安装依赖**:
    ```bash
    pip install fastapi uvicorn python-dotenv openai pypdf reportlab html2image requests
    ```

3.  **配置环境变量**:
    在项目根目录创建 `.env` 文件，并填入您的 DashScope API Key：
    ```ini
    OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
    OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
    LLM_MODEL=qwen-vl-max
    ```

## 快速开始

1.  **启动后端服务**:
    在项目根目录下运行：
    ```bash
    python -m uvicorn backend.app.main:app --reload
    ```
    服务默认运行在 `http://localhost:8000`。

2.  **访问应用**:
    打开浏览器访问 `http://localhost:8000`。

3.  **生成示例需求文档 (可选)**:
    如果您没有现成的需求文档，可以运行以下脚本生成包含中文 UI 截图的示例 PDF：
    ```bash
    # 1. 生成 HTML 截图
    python capture_screenshots.py
    # 2. 生成 PDF
    python generate_pdf.py
    ```
    生成的 `requirements_viz.pdf` 将出现在项目根目录。

4.  **生成测试用例**:
    - 在网页中点击上传 `requirements_viz.pdf`。
    - 点击“生成测试用例”按钮。
    - 等待 AI 分析完成，查看生成的图文并茂的测试用例。
    - 界面图![alt text](result/image.png)
    - 生成的测试用例图![alt text](result/image-1.png)



## 目录结构

```
TC-LLM/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 主入口
│   │   ├── services/
│   │   │   ├── ai.py            # AI 服务 (LLM 交互)
│   │   │   └── parser.py        # 文档解析 (PDF/图片提取)
│   │   ├── static/              # 静态资源 (JS/CSS/提取的图片)
│   │   │   ├── app.js           # 前端逻辑
│   │   │   └── style.css
│   │   └── templates/
│   │       └── index.html       # 主页
├── mockups/                     # HTML UI Mockup 源码
├── capture_screenshots.py       # Mockup 截图工具
├── generate_pdf.py              # 示例 PDF 生成脚本
├── requirements_viz.md          # 示例需求文本
├── requirements_viz.pdf         # 生成的示例需求文档
└── README.md                    # 项目说明文档
```

## 注意事项

- 本地开发时，PDF 中提取的图片会保存在 `backend/app/static/extracted_images/` 目录下。
- 请确保网络环境可以访问阿里云 DashScope API。

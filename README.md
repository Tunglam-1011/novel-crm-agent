# Novel CRM Agent (Phase 1)

面向小说平台的 CRM 内容生产 Agent，支持从小说样章中提取人物关系、核心冲突与高能爽点，结合 CRM 用户生命周期阶段（公域拉新、沉睡召回、追更转化）经人工确认后并行输出漫画分镜脚本（含 Phase 2 生图接口）与多渠道触达文案。

## Phase 1 核心能力

1. 输入层
   - 支持直接粘贴文本、上传 `.txt` 文件以及一键填充三套不同题材的演示样章。
   - 支持配置题材、目标客群、CRM 触达阶段、投放渠道、漫画风格、分镜格数与内容形态。
2. 第一步：小说理解与人工确认台（`/api/analyze`）
   - 提取人物关系与核心矛盾，给出候选爽点打分排序及原文引证。
   - 生成适配当前 CRM 阶段的 2 至 3 套钩子切入方案，支持人工勾选爽点并直接微调开场、升级与悬念断点。
3. 第二步：双轨并行与独立重生成
   - 漫画轨（`/api/generate/comic`）：输出角色外观锁定表（`character_lock`）、结构化分镜脚本与无文字约束生图 Prompt，支持单格重写与 Phase 2 JSON 导出。每格预留 `phase2_spec`（首格参考位 `reference_panel_index` 与叠字文本 `overlay_text`）。
   - 文案轨（`/api/generate/copy`）：按公域拉新（抖音、小红书、微博或公众号）、沉睡召回（App Push、短信或私域社群）、追更转化（站内弹窗、章末引导话术）映射渠道并产出差异化文案，附带字数上限与广告法禁用词校验。
4. 模型兼容与离线预览
   - 后端按 OpenAI 兼容协议封装，支持 DeepSeek、通义千问、火山方舟豆包、Kimi、Gemini 兼容接口及本地 Ollama。
   - 未配置 API Key 时，可使用前端网页配置弹窗临时测试连接，或点击“载入离线演示流程”完整体验全流程。

## 快速启动

Windows 用户在安装依赖并配置好环境变量后，可以直接双击根目录下的 `start.bat`，脚本会启动本地服务并在就绪后自动打开默认浏览器进入完整版页面（支持真实大模型与离线演示）。

如需命令行手动启动，可按以下步骤执行：

1. 安装依赖（当前环境若已安装 FastAPI、Uvicorn、OpenAI、Pydantic 等可跳过）：

```powershell
pip install -r requirements.txt
```

2. 配置环境变量（可选，也可在网页右上角“模型配置”中临时填写）：

```powershell
Copy-Item .env.example .env
# 编辑 .env，填入 LLM_BASE_URL、LLM_API_KEY、LLM_MODEL
```

3. 启动本地服务：

```powershell
python run.py
```

启动后在浏览器访问 `http://127.0.0.1:8000/`。

4. 运行测试：

```powershell
python -m pytest -v
```

## GitHub Pages 在线分享页构建

项目在 `docs/` 目录提供不依赖后端的纯静态分享版，用于给组员直接打开链接预览全部三篇样章、三阶段 CRM 渠道对比及导出 JSON 或 Markdown。每次修改 `frontend/` 或 `backend/sample_data.py` 后，运行以下命令重新生成 `docs/`：

```powershell
python scripts/build_pages.py
```

推上 GitHub 后，在仓库的 `Settings` 进入 `Pages`，将 `Source` 选为 `Deploy from a branch`，分支选 `main` 下的 `/docs` 目录保存即可生成在线访问链接。

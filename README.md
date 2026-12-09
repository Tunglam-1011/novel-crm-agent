# Novel CRM Agent (Phase 2)

面向小说平台的 CRM 内容生产 Agent，支持从小说样章中提取人物关系、核心冲突与高能爽点，结合 CRM 用户生命周期阶段（公域拉新、沉睡召回、追更转化）经人工确认后并行输出漫画分镜脚本、OpenAI 漫画成图与条漫拼版、以及多渠道触达文案。

## 核心能力

1. 输入层
   - 支持直接粘贴文本、上传 `.txt` 文件以及一键填充三套不同题材的演示样章。
   - 支持配置题材、目标客群、CRM 触达阶段、投放渠道、漫画风格与分镜格数（联动视频时长）。
2. 第一步：小说理解与人工确认台（`/api/analyze`）
   - 提取人物关系与核心矛盾，给出候选爽点打分排序及原文引证。
   - 生成适配当前 CRM 阶段的 2 至 3 套钩子切入方案，支持人工勾选爽点并直接微调开场、升级与悬念断点。
3. 第二步：双轨并行、OpenAI 生图与条漫拼版
   - 漫画轨（`/api/generate/comic` + `/api/generate/comic-images`）：输出角色外观锁定表（`character_lock`）、结构化分镜脚本与无文字约束生图 Prompt；接入 OpenAI Images 接口（支持 `gpt-image-1` / `gpt-image-1.5` 第 1 格参考图一致性联绘与 `dall-e-3`），支持单格 Prompt 微调与重绘、Pillow 自动叠放中文台词与竖版条漫拼版导出。
   - 文案轨（`/api/generate/copy`）：按公域拉新（抖音、小红书、公众号）、沉睡召回（App Push、短信、私域社群）、追更转化（站内弹窗、章末引导）映射渠道并产出差异化文案，并与已生成的分镜图片自动联动到真机预览中，附带字数上限与广告法禁用词校验。
4. 模型兼容与离线预览
   - 文本后端按 OpenAI 兼容协议封装，支持 OpenAI、DeepSeek、通义千问、火山方舟豆包、Kimi 及本地 Ollama；生图接口支持 OpenAI Images 及兼容代理。
   - 未配置 API Key 时，可使用前端设置弹窗临时填写测试，或在设置弹窗中点击“使用演示数据体验”（支持本地 Pillow 离线预览成图与拼版）。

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

# Phase 1 Handoff 文档

## 项目目标与当前进度

本项目为小说平台 CRM 内容营销 Agent 的 Phase 1 可运行版本。目标是在组员静态飞书演示页面基础上，落地真实可用的后端接口与独立设计的三步向导交互前端，实现输入小说样章提取爽点，并通过人工确认后拆分输出漫画分镜脚本与 CRM 分层文案。生图 API 调用与程序自动拼版留待 Phase 2 实施。

## 仓库目录与模块职责

- `run.py` 启动脚本，运行 FastAPI 服务（默认 `127.0.0.1:8000`）
- `backend/config.py` 读取 `.env` 及单次请求中的模型覆盖参数，解析 `LLMSettings`
- `backend/crm_rules.py` 定义三类 CRM 阶段规则（`acquisition`、`recall`、`conversion`）、七个渠道约束及 `validate_channel_copy` 校验器
- `backend/schemas.py` 定义前后端接口与大模型结构化输出的 Pydantic 模型
- `backend/llm_client.py` 封装 OpenAI 兼容异步调用、JSON 抽取、格式降级与失败自动修复重试
- `backend/prompts/` 存放第一步分析（`analyze_prompt.py`）、漫画分镜与单格精修（`comic_prompt.py`）、三阶段 CRM 文案（`copy_prompt.py`）提示词模板
- `backend/sample_data.py` 提供三篇内置演示样章及显式标明 `mock_preview` 的离线演示数据
- `backend/main.py` FastAPI 路由与静态页托管
- `frontend/index.html`、`frontend/styles.css`、`frontend/app.js` 独立设计的三步向导界面（阅策 CRM）。01 素材页含稿纸式编辑器与 CRM 用户旅程选择器，02 策划页含剧情看点排序与三段式切入方案编辑，03 产出页含漫画格式分镜与按渠道切换的移动端预览，并内置对 `window.__STATIC_SHARE_DATA__` 纯静态分享模式的兼容适配
- `scripts/build_pages.py` 与 `docs/` 静态分享打包脚本及生成物，支持在 GitHub Pages（无 Python 后端）下完整运行三步演示与自定义片段预览
- `tests/` 包含规则与校验单元测试、LLM 客户端容错测试、API 端到端测试及静态分享包构建测试

## 已验证事项

- 运行 `python -m pytest -v` 共 12 项测试全部通过（包含 CRM 规则校验、JSON 解析修复重试、三阶段离线预览全覆盖、模拟真实模型端到端路由）。
- 运行 `node --check frontend/app.js` 语法检查通过。
- 通过真实浏览器完成端到端交互检查，确认页面排版无错位、零控制台报错、两步确认、单格重写及 CRM 阶段切换重生成均可正常响应。

## 尚未验证与 Phase 2 待办

- 本次开发未填入真实外部大模型 Key 进行线上扣费实测，后续接入真实模型 Key 后建议点击网页右上角“模型配置”先做一次“测试连接”。
- Phase 2 接手时，可直接读取 `GenerateComicResponse` 中 `character_lock` 与每格 `panels[i].phase2_spec`（含 `reference_panel_index` 与 `overlay_text`），补充生图接口调用、单格重绘图片替换与 Pillow 自动叠字拼版功能。

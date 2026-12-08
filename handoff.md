# Phase 1 Handoff 文档

## 项目目标与当前进度

本项目为小说平台 CRM 内容营销 Agent 的 Phase 1 可运行版本。目标是在组员静态飞书演示页面基础上，落地真实可用的后端接口与独立设计的三步向导交互前端，实现输入小说样章提取爽点，并通过人工确认后拆分输出漫画分镜脚本与 CRM 分层文案。生图 API 调用与程序自动拼版留待 Phase 2 实施。

## 仓库目录与模块职责

- `run.py` 启动脚本，运行 FastAPI 服务（默认 `127.0.0.1:8000`），支持 `--open`（就绪后自动打开浏览器）、`--no-reload`、`--host` 与 `--port` 参数
- `start.bat` Windows 一键启动脚本，检查 Python 环境与依赖后执行 `run.py --open --no-reload`，并在服务就绪后自动打开浏览器（保留 `docs/` 静态分享页供在线预览）
- `backend/config.py` 读取 `.env` 及单次请求覆盖参数，解析文本模型配置 `LLMSettings` 与预留生图接口配置 `ImageSettings`
- `backend/crm_rules.py` 定义三类 CRM 阶段规则（`acquisition`、`recall`、`conversion`）、八个原生渠道约束（含 `format_label`、`media_type` 与时长估算 `estimate_video_duration`）、通用画风与福利权益常量，以及 `validate_channel_copy` 校验器（含无福利模式优惠词拦截与多文本池检测）
- `backend/schemas.py` 定义前后端接口与大模型结构化输出的 Pydantic 模型（新增 `VideoSegment` 抖音时间轴镜头模型、`ImageOverride` / `ImageConfigTestRequest` / `GenerateComicImagesRequest` Phase 2 生图配置与请求契约，`GenerateCopyRequest` 支持 `panel_count` 与 `storyboard_panels` 联动，`ChannelCopyItem` 包含 `format_label`、`media_type` 与 `video_segments`）
- `backend/llm_client.py` 封装 OpenAI 兼容异步调用、JSON 抽取、格式降级、失败自动修复重试以及生图接口预留连通性校验 `test_image_connection`
- `backend/prompts/` 存放第一步分析（`analyze_prompt.py`）、漫画分镜与单格精修（`comic_prompt.py`）、三阶段八渠道原生内容（`copy_prompt.py`）提示词模板
- `backend/sample_data.py` 提供三篇中性标签演示样章（样章一、样章二、样章三）及显式标明 `mock_preview` 的离线演示数据，按八大渠道原生格式与分镜格数生成对应内容（含无福利与有福利模式）
- `backend/main.py` FastAPI 路由与静态页托管（包含 `POST /api/image/config/test` 生图配置测试与 `POST /api/generate/comic-images` Phase 2 预留接口，`GET /api/health` 返回掩码后的文本与生图默认配置）
- `frontend/index.html`、`frontend/styles.css`、`frontend/app.js` 独立设计的三步向导界面（阅策 CRM）。01 素材页去除全局“内容形态”下拉框，分镜格数联动视频时长（3 格约30秒、4 格约45秒、5 格约60秒），渠道芯片标出各自原生形态；03 产出页“渠道内容”支持抖音切镜播放器与时间轴编辑、小红书四图卡切换、微信公众号条漫插槽、70 字短信统计与私域社群小程序卡预览；右上角设置弹窗拆分“文本脚本模型”（新增 OpenAI 预设，默认模型 `gpt-6-terra`）与“生图接口（Phase 2 预留）”（OpenAI Images 协议、画幅与质量配置及独立测试保存）
- `scripts/build_pages.py` 与 `docs/` 静态分享打包脚本及生成物，支持在 GitHub Pages（无 Python 后端）下完整运行三步演示与自定义片段预览
- `tests/` 包含规则与校验单元测试、LLM 与生图接口测试、API 端到端测试、静态分享包构建测试及启动器测试

## 已验证事项

- 运行 `python scripts/build_pages.py` 重新生成 `docs/` 静态分享包成功。
- 运行 `python -m pytest tests -v` 共 20 项测试全部通过（包含 8 渠道解析与合规校验、JSON 解析修复重试、`test_image_connection` 模型检索与 404 回退、`/api/health` 生图默认值、`/api/image/config/test` 与 `/api/generate/comic-images` 501 预留契约、全样本离线预览、静态打包测试及启动器测试）。
- 运行 `node --check` 检查 `frontend/app.js` 与 `docs/app.js` 全部通过。
- 通过真实浏览器在 `1440×900` 分辨率下完成设置弹窗验证：确认“文本脚本模型”包含 OpenAI 预设（`https://api.openai.com/v1` / `gpt-6-terra`）、“生图接口（Phase 2 预留）”支持 OpenAI Images 预设与画幅/质量选择、无 Key 点击测试弹出预期提醒、保存后重新打开两个标签页配置均持久保留，零控制台报错与零布局溢出。

## 尚未验证与 Phase 2 待办

- 本次开发未填入真实外部大模型或生图 API Key 进行线上扣费实测，后续接入真实 Key 后可在右上角“设置”对应标签页点击“测试连接”确认可用性。
- Phase 2 接手时，前端已预留 `sessionStorage` 中的 `novel_crm_image_override`（或服务端 `.env` 中的 `IMAGE_*` 变量），后端已预留 `POST /api/generate/comic-images`（`GenerateComicImagesRequest`），可直接结合 `character_lock` 与 `panels[i].phase2_spec`（`reference_panel_index` 与 `overlay_text`）接入 `/v1/images/generations` 实际出图、单格重绘与自动拼版。

# Phase 2 Handoff 文档

## 项目目标与当前进度

本项目为面向番茄小说的 CRM 内容营销 Agent 的 Phase 2 可运行版本。在 Phase 1 提取小说爽点、人工确认与双轨分镜和文案生成的基础上，已接入基于 OpenAI Images 协议（`gpt-image-1` / `gpt-image-1.5` / `dall-e-3` 及兼容代理）的漫画成图渲染、第 1 格参考图一致性联绘（`images.edit` 与自动回退）、单格重绘、Pillow 中文台词叠字与竖版条漫拼版，以及 03 产出页渠道真机联动预览。

## 仓库目录与模块职责

- `run.py` 启动脚本，运行 FastAPI 服务（默认 `127.0.0.1:8000`），支持 `--open`（就绪后自动打开浏览器）、`--no-reload`、`--host` 与 `--port` 参数
- `start.bat` Windows 一键启动脚本，检查 Python 环境与依赖后执行 `run.py --open --no-reload`，并在服务就绪后自动打开浏览器（保留 `docs/` 静态分享页供在线预览）
- `backend/config.py` 读取 `.env` 及单次请求覆盖参数，解析文本模型配置 `LLMSettings` 与生图模型配置 `ImageSettings`
- `backend/crm_rules.py` 定义三类 CRM 阶段规则（`acquisition`、`recall`、`conversion`）、八个原生渠道约束（含 `format_label`、`media_type` 与时长估算 `estimate_video_duration`）、通用画风与福利权益常量，以及 `validate_channel_copy` 校验器（含无福利模式优惠词拦截与多文本池检测）
- `backend/schemas.py` 定义前后端接口与大模型结构化输出的 Pydantic 模型（包含 `Phase2ImageSlot` 成图状态/URL/一致性模式字段、`GenerateComicImagesRequest` 与 `GenerateComicImagesResponse` 等）
- `backend/llm_client.py` 封装 OpenAI 兼容异步调用、JSON 抽取、格式降级、失败自动修复重试以及生图接口连通性校验 `test_image_connection`
- `backend/image_service.py` Phase 2 生图核心模块：负责模型参数规范化（区分 `gpt-image-*` 与 `dall-e-3`）、角色锚点与参考图提示词拼装、流式逐格进度生成 `iter_generate_comic_images` 与 `iter_demo_comic_images`（开启首格参考时第 1 格定妆完成后立即回传展示，随后其余格 `Semaphore(5)` 并发出图并通过 `asyncio.as_completed` 出一张推一张；取消勾选首格参考或使用非参考模型时全格同时并发起跑）、单格重绘、Pillow 竖版条漫拼版与中文台词叠字（输出至 `outputs/comics/{batch_id}/`）
- `backend/prompts/` 存放第一步分析（`analyze_prompt.py`）、漫画分镜与单格精修（`comic_prompt.py`）、三阶段八渠道原生内容（`copy_prompt.py`，已适配番茄小说品牌与短信签名）提示词模板
- `backend/sample_data.py` 提供三篇中性标签演示样章（样章一、样章二、样章三）及显式标明 `mock_preview` 的离线演示数据（含 `【番茄小说】` 短信与小程序引导文案）
- `backend/main.py` FastAPI 路由与静态页托管（包含 `POST /api/image/config/test`、`POST /api/generate/comic-images`、`POST /api/generate/comic-images/stream`、`POST /api/demo/comic-images`、`POST /api/demo/comic-images/stream` 与安全校验的 `GET /outputs/comics/{batch_id}/{filename}`，`GET /api/health` 返回 `phase: "phase2"` 及非敏感默认配置）
- `frontend/index.html`、`frontend/styles.css`、`frontend/app.js` 番茄小说 CRM 三步向导界面：02 策划页人物卡片与核心矛盾支持自动换行不截断；03 产出页“漫画分镜”默认固定开启第 1 格定妆参考图联绘（移除不参考选项），支持流式逐格实时上屏、单格生成重绘与条漫长图预览；“渠道内容”顶栏改为只读当前目标徽章与“切换目标”跳回 01 素材页避免重复切换，App Push 补全暗色锁屏通知样式与品牌展示（含番茄小说精选、1069 番茄小说、番茄书友追更群、@番茄漫剧社等）；设置弹窗“生图模型”标签页支持 `gpt-image-1`、`gpt-image-1.5`、`dall-e-3` 与兼容代理快捷预设
- `scripts/build_pages.py` 与 `docs/` 静态分享打包脚本及生成物，支持在 GitHub Pages（无 Python 后端）下完整运行三步演示与客户端 SVG 漫画预览图
- `tests/` 包含规则与校验单元测试、LLM 与生图接口测试（`test_image_service.py`）、API 端到端测试、静态分享包构建测试及启动器测试

## 已验证事项

- 运行 `python scripts/build_pages.py` 重新生成 `docs/` 静态分享包成功。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查全部通过。
- 运行 `python -m pytest tests -v` 共 29 项测试全部通过（全量在本地 Mock 和离线环境下运行，未调用任何外部实时 API）。
- 通过真实浏览器在 `1440×900` 分辨率下于 `http://127.0.0.1:8769/` 严格采用离线演示模式（不触发任何外部 API）完成复核：确认 `01 素材` 显示“番茄小说 CRM · 内容运营工作台”，`02 策划` 人物横条 `.cast-line` 与核心矛盾均自动换行完整展示、零横向截断，`03 漫画分镜` 已移除 `#chk-ref-consistency` 勾选项并固定默认参考首图，`03 渠道内容` 顶栏显示“当前目标 · 沉睡召回”与“切换目标”按钮（点击后返回 01 素材）、App Push 暗色锁屏通知卡完整显示“番茄小说”与标题正文、短信和私域社群文案完成番茄小说品牌替换，零控制台报错。

## 尚未验证与后续说明

- 若用户使用自建或第三方 OpenAI 中转站，需确保 `IMAGE_MODEL` 填写该账号分组实际支持的模型名（如 `gpt-image-2.5`）；`POST /api/image/config/test` 已支持在 `/models` 列表存在时提前核对目标模型是否可用。

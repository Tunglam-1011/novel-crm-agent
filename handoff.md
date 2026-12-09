# Phase 2 Handoff 文档

## 项目目标与当前进度

本项目为面向番茄小说的 CRM 内容营销 Agent 的 Phase 2 可运行版本。在 Phase 1 提取小说爽点、人工确认与双轨分镜和文案生成的基础上，已接入基于 OpenAI Images 协议（`gpt-image-1` / `gpt-image-1.5` / `dall-e-3` 及兼容代理）的漫画成图渲染、第 1 格参考图一致性联绘（`images.edit` 与自动回退）、单格重绘、Pillow 中文台词叠字与竖版条漫拼版，以及 03 产出页渠道真机联动预览。

## 仓库目录与模块职责

- `run.py` 启动脚本，运行 FastAPI 服务（默认 `127.0.0.1:8000`），支持 `--open`（就绪后自动打开浏览器）、`--no-reload`、`--host` 与 `--port` 参数
- `start.bat` Windows 一键启动脚本，检查 Python 环境与依赖后执行 `run.py --open --no-reload`，并在服务就绪后自动打开浏览器（保留 `docs/` 静态分享页供在线预览）
- `backend/config.py` 读取 `.env` 及单次请求覆盖参数，解析文本模型配置 `LLMSettings` 与生图模型配置 `ImageSettings`
- `backend/crm_rules.py` 定义三类 CRM 阶段规则（`acquisition`、`recall`、`conversion`）、八个细分人群与触发场景（`CRMSubScenario`，含触发时机、用户状态、策略提示与核心指标）、八个原生渠道约束（含 `format_label`、`media_type` 与时长估算 `estimate_video_duration`）、通用画风与福利权益常量，以及 `validate_channel_copy` 校验器（含无福利模式优惠词拦截与多文本池检测）
- `backend/schemas.py` 定义前后端接口与大模型结构化输出的 Pydantic 模型（包含 `crm_sub_scenario` 细分场景字段、`Phase2ImageSlot` 成图状态/URL/一致性模式字段、`GenerateComicRequest` 新增 `chapter_summary` 字段、`GenerateComicImagesRequest` 与 `GenerateComicImagesResponse` 等）
- `backend/llm_client.py` 封装 OpenAI 兼容异步调用（支持按环节传入 `max_tokens` 上限）、JSON 抽取、格式降级、失败自动修复重试以及生图接口连通性校验 `test_image_connection`
- `backend/image_service.py` Phase 2 生图核心模块：负责模型参数规范化（区分 `gpt-image-*` 与 `dall-e-3`）、角色锚点与参考图提示词拼装、流式逐格进度生成 `iter_generate_comic_images` 与 `iter_demo_comic_images`（开启首格参考时第 1 格定妆完成后立即回传展示，随后其余格 `Semaphore(5)` 并发出图并通过 `asyncio.as_completed` 出一张推一张）、单格重绘、Pillow 竖版条漫拼版与中文台词叠字（输出至 `outputs/comics/{batch_id}/`）
- `backend/prompts/` 存放第一步分析（`analyze_prompt.py`，正文前置利好前缀缓存、精简解释长度）、漫画分镜与单格精修（`comic_prompt.py`，去掉逐格重复 `negative_prompt` 输出、改用 `chapter_summary` 与爽点原文摘录替代 6000 字全量重传、单格精修仅带剧情衔接字段）、三阶段八渠道原生内容（`copy_prompt.py`，精简上下文并将抖音 `body` 留空由后端按时间轴自动拼接）提示词模板
- `backend/sample_data.py` 提供三篇中性标签演示样章（样章一、样章二、样章三）及显式标明 `mock_preview` 的离线演示数据（含 `【番茄小说】` 短信与小程序引导文案）
- `backend/main.py` FastAPI 路由与静态页托管（包含 `max_tokens` 分环节预算控制、`POST /api/image/config/test`、`POST /api/generate/comic-images`、`POST /api/generate/comic-images/stream`、`POST /api/demo/comic-images`、`POST /api/demo/comic-images/stream` 与安全校验的 `GET /outputs/comics/{batch_id}/{filename}`，`GET /api/health` 返回 `phase: "phase2"` 及非敏感默认配置）
- `frontend/index.html`、`frontend/styles.css`、`frontend/app.js`、`frontend/tomato-icon.webp` 番茄小说 CRM 三步向导界面：网页标签图标、顶部品牌角标及 App Push、短信、社群小程序、信息流卡片均替换为 `tomato-icon.webp`；`01 素材` 新增阶段联动的“细分人群与触发场景”选择与指标展示；`02 策划` 人物卡片与核心矛盾支持自动换行，底部操作栏上方放置“内容规格”栏；`03 产出`“漫画分镜”默认固定开启第 1 格定妆参考图联绘，支持流式逐格实时上屏与条漫长图预览，“导出分享 HTML”按钮可将当前已生成的分镜实图、拼版长图与渠道文案打包内嵌为单个自包含 HTML 文件供离线分享；“渠道内容”顶栏显示当前阶段与细分场景标签，并将分镜漫画图复用至 App Push 右侧缩略图、站内弹窗视觉头图、章末下章名场面剧透卡与其余图文渠道，配备分镜选格器 `#device-panel-picker` 与一键 Canvas 成品配图 PNG 导出 `#btn-export-channel-img`
- `scripts/build_pages.py` 与 `docs/` 静态分享打包脚本及生成物，支持在 GitHub Pages（无 Python 后端）下完整运行三步演示与客户端 SVG 漫画预览图，同时生成可双击直接离线打开的独立单文件 [share.html](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/docs/share.html)
- `tests/` 包含规则与校验单元测试、LLM 与生图接口测试（`test_image_service.py`）、API 端到端测试、静态分享包构建测试及启动器测试

## 已验证事项

- 运行 `python scripts/build_pages.py` 重新生成 `docs/` 静态分享包（含 `docs/tomato-icon.webp`）成功。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查全部通过。
- 运行 `python -m pytest tests -v` 共 32 项测试全部通过（新增 `/api/metadata` `sub_scenarios` 校验与 `test_sub_scenario_resolution_and_prompt_injection`；全量在本地 Mock 和离线环境下运行，未调用任何外部实时 API）。
- 通过真实浏览器在 `http://127.0.0.1:8769/` 完成 `01 素材` 与 `02 策划` 细分场景联动复核（初测捕获 `getPanelImageUrl` 缺失报错后已补回并重建 `docs/`、通过全部 32 项 pytest 与 JS 语法检查；因本地 C 盘可用空间降至 0 GB，浏览器二次复核写盘受阻，待清理 C 盘空间后可再做 `03 渠道内容` 截图验收）。

## 尚未验证与后续说明

- 若用户使用自建或第三方 OpenAI 中转站，需确保 `IMAGE_MODEL` 填写该账号分组实际支持的模型名（如 `gpt-image-2.5`）；`POST /api/image/config/test` 已支持在 `/models` 列表存在时提前核对目标模型是否可用。

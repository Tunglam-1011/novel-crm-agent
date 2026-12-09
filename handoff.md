# Phase 2 Handoff 文档

## 项目目标与当前进度

本项目为小说平台 CRM 内容营销 Agent 的 Phase 2 可运行版本。在 Phase 1 提取小说爽点、人工确认与双轨分镜/文案生成的基础上，现已完整接入基于 OpenAI Images 协议（`gpt-image-1` / `gpt-image-1.5` / `dall-e-3` 及兼容代理）的漫画成图渲染、第 1 格参考图一致性联绘（`images.edit` 与自动回退）、单格重绘、Pillow 中文台词叠字与竖版条漫拼版，以及 03 产出页渠道真机联动预览。

## 仓库目录与模块职责

- `run.py` 启动脚本，运行 FastAPI 服务（默认 `127.0.0.1:8000`），支持 `--open`（就绪后自动打开浏览器）、`--no-reload`、`--host` 与 `--port` 参数
- `start.bat` Windows 一键启动脚本，检查 Python 环境与依赖后执行 `run.py --open --no-reload`，并在服务就绪后自动打开浏览器（保留 `docs/` 静态分享页供在线预览）
- `backend/config.py` 读取 `.env` 及单次请求覆盖参数，解析文本模型配置 `LLMSettings` 与生图模型配置 `ImageSettings`
- `backend/crm_rules.py` 定义三类 CRM 阶段规则（`acquisition`、`recall`、`conversion`）、八个原生渠道约束（含 `format_label`、`media_type` 与时长估算 `estimate_video_duration`）、通用画风与福利权益常量，以及 `validate_channel_copy` 校验器（含无福利模式优惠词拦截与多文本池检测）
- `backend/schemas.py` 定义前后端接口与大模型结构化输出的 Pydantic 模型（包含 `Phase2ImageSlot` 成图状态/URL/一致性模式字段、`GenerateComicImagesRequest` 与 `GenerateComicImagesResponse` 等）
- `backend/llm_client.py` 封装 OpenAI 兼容异步调用、JSON 抽取、格式降级、失败自动修复重试以及生图接口连通性校验 `test_image_connection`
- `backend/image_service.py` Phase 2 生图核心模块：负责模型参数规范化（区分 `gpt-image-*` 与 `dall-e-3`）、角色锚点与参考图提示词拼装、第 1 格定妆先行出图 + 其余格 `images.edit` 一致性联绘（遇代理不支持时自动回退 `images.generate`）、单格重绘、Pillow 竖版条漫拼版与中文台词叠字（输出至 `outputs/comics/{batch_id}/`），以及离线演示图渲染 `generate_demo_comic_images`
- `backend/prompts/` 存放第一步分析（`analyze_prompt.py`）、漫画分镜与单格精修（`comic_prompt.py`）、三阶段八渠道原生内容（`copy_prompt.py`）提示词模板
- `backend/sample_data.py` 提供三篇中性标签演示样章（样章一、样章二、样章三）及显式标明 `mock_preview` 的离线演示数据
- `backend/main.py` FastAPI 路由与静态页托管（包含 `POST /api/image/config/test`、`POST /api/generate/comic-images`、`POST /api/demo/comic-images` 与安全校验的 `GET /outputs/comics/{batch_id}/{filename}`，`GET /api/health` 返回 `phase: "phase2"` 及非敏感默认配置）
- `frontend/index.html`、`frontend/styles.css`、`frontend/app.js` 阅策 CRM 三步向导界面：03 产出页“漫画分镜”新增成图控制栏（一键出图、首格参考一致性开关、单格生成/重绘、Prompt 在线微调、原图下载与条漫拼版长图灯箱预览）；“渠道内容”中抖音、小红书、微信公众号与私域社群真机预览自动联动已生成的分镜成图；设置弹窗“生图模型”标签页支持 `gpt-image-1`、`gpt-image-1.5`、`dall-e-3` 与兼容代理快捷预设
- `scripts/build_pages.py` 与 `docs/` 静态分享打包脚本及生成物，支持在 GitHub Pages（无 Python 后端）下完整运行三步演示与客户端 SVG 漫画预览图
- `tests/` 包含规则与校验单元测试、LLM 与生图接口测试（`test_image_service.py`）、API 端到端测试、静态分享包构建测试及启动器测试

## 已验证事项

- 运行 `python scripts/build_pages.py` 重新生成 `docs/` 静态分享包成功。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查全部通过。
- 运行 `python -m pytest tests -v` 共 27 项测试全部通过（覆盖 `gpt-image-*` 与 `dall-e-3` 参数规范化、`images.edit` 参考图联绘与 404 回退、URL 图片下载与部分失败容错、单格重绘复用 `batch_id`、Pillow 条漫拼版生成、路径穿越拦截、Mock Live `/api/generate/comic-images` 与 `/api/demo/comic-images` 及 `/outputs/comics/` 静态 PNG 返回，以及生图模型列表不匹配拦截）。
- 通过真实浏览器在 `1440×900` 分辨率下于 `http://127.0.0.1:8769/` 完成端到端复核：确认设置弹窗“生图模型”4 个预设与 `auto` 质量选项正常、演示流程生成全部 4 格预览成图与 `strip.png` 条漫拼版、单格重绘实时更新且无报错、灯箱查看长图正常、切换至“渠道内容”后抖音/小红书/微信公众号真机预览均正确加载对应分镜图片，零控制台报错、零失败请求且无横向布局溢出。
- 使用真实配置的 `.env` 完成全流程实时接口实测：文本模型 `deepseek-flash` 通过 `/api/config/test`、`/api/analyze`、`/api/generate/comic` 与 `/api/generate/copy`（8 渠道合规校验生效）；生图模型 `gpt-image-2.5` 通过 `/api/image/config/test` 与 `/api/generate/comic-images`（3 格全部成功，`reference_edit` 首格参考图联绘生效，输出 `panel_1..3.png` 与 `strip.png`）。

## 尚未验证与后续说明

- 若用户使用自建或第三方 OpenAI 中转站，需确保 `IMAGE_MODEL` 填写该账号分组实际支持的模型名（如 `gpt-image-2.5`）；`POST /api/image/config/test` 已支持在 `/models` 列表存在时提前核对目标模型是否可用。

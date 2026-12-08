# Phase 1 Handoff 文档

## 项目目标与当前进度

本项目为小说平台 CRM 内容营销 Agent 的 Phase 1 可运行版本。目标是在组员静态飞书演示页面基础上，落地真实可用的后端接口与独立设计的三步向导交互前端，实现输入小说样章提取爽点，并通过人工确认后拆分输出漫画分镜脚本与 CRM 分层文案。生图 API 调用与程序自动拼版留待 Phase 2 实施。

## 仓库目录与模块职责

- `run.py` 启动脚本，运行 FastAPI 服务（默认 `127.0.0.1:8000`），支持 `--open`（就绪后自动打开浏览器）、`--no-reload`、`--host` 与 `--port` 参数
- `start.bat` Windows 一键启动脚本，检查 Python 环境与依赖后执行 `run.py --open --no-reload`，并在服务就绪后自动打开浏览器（保留 `docs/` 静态分享页供在线预览）
- `backend/config.py` 读取 `.env` 及单次请求中的模型覆盖参数，解析 `LLMSettings`
- `backend/crm_rules.py` 定义三类 CRM 阶段规则（`acquisition`、`recall`、`conversion`）、八个原生渠道约束（含 `format_label`、`media_type` 与时长估算 `estimate_video_duration`）、通用画风与福利权益常量，以及 `validate_channel_copy` 校验器（含无福利模式优惠词拦截与多文本池检测）
- `backend/schemas.py` 定义前后端接口与大模型结构化输出的 Pydantic 模型（新增 `VideoSegment` 抖音时间轴镜头模型，`GenerateCopyRequest` 支持 `panel_count` 与 `storyboard_panels` 联动，`ChannelCopyItem` 包含 `format_label`、`media_type` 与 `video_segments`）
- `backend/llm_client.py` 封装 OpenAI 兼容异步调用、JSON 抽取、格式降级与失败自动修复重试
- `backend/prompts/` 存放第一步分析（`analyze_prompt.py`）、漫画分镜与单格精修（`comic_prompt.py`）、三阶段八渠道原生内容（`copy_prompt.py`）提示词模板
- `backend/sample_data.py` 提供三篇中性标签演示样章（样章一、样章二、样章三）及显式标明 `mock_preview` 的离线演示数据，按八大渠道原生格式与分镜格数生成对应内容（含无福利与有福利模式）
- `backend/main.py` FastAPI 路由与静态页托管
- `frontend/index.html`、`frontend/styles.css`、`frontend/app.js` 独立设计的三步向导界面（阅策 CRM）。01 素材页去除全局“内容形态”下拉框，分镜格数联动视频时长（3 格约30秒、4 格约45秒、5 格约60秒），渠道芯片标出各自原生形态；03 产出页“渠道内容”中抖音支持左侧分镜播放器切镜与右侧时间轴花字/口播实时编辑联动，小红书支持 4 页滑动图卡切换，微信公众号支持条漫插槽预览，短信通知实时统计 70 字以内，私域社群含配图建议与小程序直达卡；模型配置与演示数据入口收进右上角设置弹窗
- `scripts/build_pages.py` 与 `docs/` 静态分享打包脚本及生成物，支持在 GitHub Pages（无 Python 后端）下完整运行三步演示与自定义片段预览
- `tests/` 包含规则与校验单元测试、LLM 客户端容错测试、API 端到端测试、静态分享包构建测试及启动器测试

## 已验证事项

- 运行 `python scripts/build_pages.py` 重新生成 `docs/` 静态分享包成功。
- 运行 `python -m pytest tests -v` 共 19 项测试全部通过（包含 8 渠道解析、70 字短信与抖音 `extra_texts` 无福利拦截校验、JSON 解析修复重试、全样本三阶段八渠道离线预览、模拟真实模型接口、静态打包测试及 `start.bat` 与 `run.py` 启动器测试）。
- 运行 `node --check` 检查 `frontend/app.js` 与 `docs/app.js` 全部通过。
- 通过真实浏览器在 `1440×900` 分辨率下完成验证：确认 `01 素材` 移除 `#format-select`、展示格数关联时长及渠道原生形态标签；确认 `03 渠道内容` 抖音分镜播放器切镜、时间轴在线修改保持焦点且左侧画面即时更新、`小红书` 四图卡切换、`微信公众号` 分镜插槽、以及 `沉睡召回`（App Push、55/70 字短信、私域社群小程序卡）和 `追更转化` 全部正常，零控制台报错且 `.v-sub` 与 `.v-side` 保持 `16px` 间距无重叠。

## 尚未验证与 Phase 2 待办

- 本次开发未填入真实外部大模型 Key 进行线上扣费实测，后续接入真实模型 Key 后建议点击网页右上角“模型配置”先做一次“测试连接”。
- Phase 2 接手时，可直接读取 `GenerateComicResponse` 中 `character_lock` 与每格 `panels[i].phase2_spec`（含 `reference_panel_index` 与 `overlay_text`），补充生图接口调用、单格重绘图片替换与 Pillow 自动叠字拼版功能。

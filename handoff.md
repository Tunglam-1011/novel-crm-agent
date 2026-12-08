# Phase 1 Handoff 文档

## 项目目标与当前进度

本项目为小说平台 CRM 内容营销 Agent 的 Phase 1 可运行版本。目标是在组员静态飞书演示页面基础上，落地真实可用的后端接口与独立设计的三步向导交互前端，实现输入小说样章提取爽点，并通过人工确认后拆分输出漫画分镜脚本与 CRM 分层文案。生图 API 调用与程序自动拼版留待 Phase 2 实施。

## 仓库目录与模块职责

- `run.py` 启动脚本，运行 FastAPI 服务（默认 `127.0.0.1:8000`），支持 `--open`（就绪后自动打开浏览器）、`--no-reload`、`--host` 与 `--port` 参数
- `start.bat` Windows 一键启动脚本，检查 Python 环境与依赖后执行 `run.py --open --no-reload`，并在服务就绪后自动打开浏览器（保留 `docs/` 静态分享页供在线预览）
- `backend/config.py` 读取 `.env` 及单次请求中的模型覆盖参数，解析 `LLMSettings`
- `backend/crm_rules.py` 定义三类 CRM 阶段规则（`acquisition`、`recall`、`conversion`）、七个渠道约束、通用画风与福利权益常量，以及 `validate_channel_copy` 校验器（含无福利模式优惠词拦截）
- `backend/schemas.py` 定义前后端接口与大模型结构化输出的 Pydantic 模型（第一步解析新增 `inferred_genre` 与 `suggested_visual_style` 自动识别字段，输入与文案请求新增 `offer_incentive`）
- `backend/llm_client.py` 封装 OpenAI 兼容异步调用、JSON 抽取、格式降级与失败自动修复重试
- `backend/prompts/` 存放第一步分析（`analyze_prompt.py`）、漫画分镜与单格精修（`comic_prompt.py`）、三阶段 CRM 文案（`copy_prompt.py`）提示词模板
- `backend/sample_data.py` 提供三篇中性标签演示样章（样章一、样章二、样章三）及显式标明 `mock_preview` 的离线演示数据，覆盖无福利与有福利两种模式
- `backend/main.py` FastAPI 路由与静态页托管
- `frontend/index.html`、`frontend/styles.css`、`frontend/app.js` 独立设计的三步向导界面（阅策 CRM）。01 素材页去除引导长文并将设置分为“触达目标”与“内容规格”两组，02 策划页采用横向人物条、单行核心矛盾与流式底部操作栏，03 产出页默认折叠角色锚点细节与策略说明以突出分镜格及三栏手机预览与文案编辑区；模型配置与演示数据入口收进右上角设置弹窗
- `scripts/build_pages.py` 与 `docs/` 静态分享打包脚本及生成物，支持在 GitHub Pages（无 Python 后端）下完整运行三步演示与自定义片段预览
- `tests/` 包含规则与校验单元测试、LLM 客户端容错测试、API 端到端测试、静态分享包构建测试及启动器测试

## 已验证事项

- 运行 `python -m pytest tests -v` 共 18 项测试全部通过（包含规则与无福利拦截校验、JSON 解析修复重试、全样本双福利三阶段离线预览、模拟真实模型接口、静态打包测试及 `start.bat` 与 `run.py` 启动器测试）。
- 运行 `node --check` 检查 `frontend/app.js` 与 `docs/app.js` 全部通过。
- 通过真实浏览器在 `1440×900` 与 `1100×800` 分辨率下完成三步流程验证，确认主界面无开发期字样、四处折叠说明开关正常展开收起、策划页底部操作栏无遮挡、单格重写与在线改字同步手机预览均正常工作，零控制台报错与零失败请求。

## 尚未验证与 Phase 2 待办

- 本次开发未填入真实外部大模型 Key 进行线上扣费实测，后续接入真实模型 Key 后建议点击网页右上角“模型配置”先做一次“测试连接”。
- Phase 2 接手时，可直接读取 `GenerateComicResponse` 中 `character_lock` 与每格 `panels[i].phase2_spec`（含 `reference_panel_index` 与 `overlay_text`），补充生图接口调用、单格重绘图片替换与 Pillow 自动叠字拼版功能。

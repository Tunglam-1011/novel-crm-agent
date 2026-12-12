# 项目更新记录（Update Log）

## 2026-12-12 新增「AI辅助生成」自动显式水印并输出组员 B、C 的 PPT 修改清单

### 改动原因
- 对齐组员 B、C 部分 PPT 中关于 AI 内容依法显式标识的合规要求，让后端生成分镜图、条漫拼版、前端渠道配图导出及静态分享预览图自动带有「AI辅助生成」水印；同时沉淀 B、C 部分与产品现状的差异，供组员修改 PPT。

### 改动内容
- [image_service.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/image_service.py)：新增 `AI_WATERMARK_TEXT = "AI辅助生成"` 与 `apply_ai_watermark`，在实图落盘与离线演示分镜图右上角自动加半透明胶囊水印（`images.edit` 参考图仍传无水印原始字节，防止污染后续格），并在 `stitch_comic_strip` 顶部副标题同步标注 `AI辅助生成`。
- [app.js](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/app.js)：在 `exportChannelAssetPng` Canvas 导出图右上角及 `buildStaticPanelSvgDataUrl`、`buildStaticStripSvgDataUrl` 静态预览图中同步添加「AI辅助生成」水印。
- [test_image_service.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/tests/test_image_service.py)：新增 `test_apply_ai_watermark_preserves_dimensions_and_marks_top_right` 单元测试。
- [MKT6013_BC组员PPT修改清单.md](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/MKT6013_BC组员PPT修改清单.md)：新增给组员 B、C 的分页 PPT 修改清单与核对点。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功重建 `docs/`。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v --basetemp=.pytest_tmp` 共 34 项测试全部通过。

## 2026-12-12 修复渠道文案 JSON 解析失败（放宽 max_tokens 并增强引号与换行容错）

### 改动原因
- 多渠道文案生成时 `max_tokens=2000` 偏紧易触发截断，且 `_escape_inner_quotes` 遇到字符串内未转义英文双引号紧接 `,` 或 `:` 时会误判为 JSON 字段结束，触发 `Expecting ',' delimiter`。

### 改动内容
- [main.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/main.py)：将 `/api/generate/copy` 的 `max_tokens` 从 `2000` 放宽至 `3600`。
- [llm_client.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/llm_client.py)：增强 `_escape_inner_quotes`，校验 `:` 仅闭合对象键名、`,` 后需为合法 JSON 后续字符才闭合，并自动转义字符串内部裸换行符。
- [copy_prompt.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/prompts/copy_prompt.py)：补充要求正文对白统一使用中文弯引号 `“”`、避免未转义英文双引号。
- [test_llm_client.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/tests/test_llm_client.py)：扩充回归测试覆盖 `",`、`":` 与裸换行修复。

### 测试与检查结果
- 运行 `python -m pytest tests -v --basetemp=.pytest_tmp` 共 33 项测试全部通过。

## 2026-12-11 优化公众号与章末引导预览细节

### 改动原因
- 公众号渠道副标签「条漫长图文」生硬，预览顶部多出一栏且带摘要框；章末引导已是阅读页内触发，底部按钮文案不需要再写「加书架」。

### 改动内容
- [crm_rules.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/crm_rules.py) 与 [app.js](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/app.js)：微信公众号副标签统一为 `图文长文`；`renderCopy` 优先读取最新渠道规格标签。
- [app.js](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/app.js) 与 [styles.css](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/styles.css)：移除公众号预览顶部 `.oa-bar` 和摘要框 `.oa-digest`，在文章标题下方新增蓝色作者小字行 `.oa-author`（`番茄小说精选 今天`）。
- [crm_rules.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/crm_rules.py)、[sample_data.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/sample_data.py) 与 [app.js](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/app.js)：章末引导引导动作统一改为 `继续看下一章`，去掉「加书架」。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功重建 `docs/`。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v --basetemp=.pytest_tmp` 共 33 项测试全部通过。

## 2026-12-11 修复抖音与公众号真机预览样式与文案细节

### 改动原因
- 抖音预览存在镜号时间胶囊换行、口播框 4 行截断显示不全、右侧互动按钮缺少点赞/评论/收藏/分享图标及底部「置顶搜索」用词不自然的问题；公众号顶栏「条漫长图文」表述生硬。

### 改动内容
- [styles.css](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/styles.css)：`.v-badge` 增加 `white-space: nowrap; flex-shrink: 0` 防止时间换行；收紧 `.v-stage` 间距并移除 `.v-sub` 4 行截断，确保口播正文完整展示；新增 `.v-act` 纵向图标样式。
- [app.js](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/app.js) 与 [crm_rules.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/crm_rules.py)：补齐抖音右侧点赞、评论、收藏、分享四项白色 SVG 图标，将「置顶搜索」改为「相关搜索」，将公众号预览顶栏「条漫长图文」改为「今日推文」（渠道副标签同步调整为「图文推文」）。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功重建 `docs/`。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v --basetemp=.pytest_tmp` 共 33 项测试全部通过。

## 2026-12-11 增强人群差异化投放并将客群切换迁至第 03 步

### 改动原因
- 此前 `target_audience` 仅作为一行背景字符串透传，且离线演示模式完全忽略客群差异；同时客群选框放在第 01 步，切换性别或年龄需要退回重跑前两步。

### 改动内容
- **人群画像规则与文案 Prompt 注入**（[crm_rules.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/crm_rules.py)、[copy_prompt.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/prompts/copy_prompt.py)）：新增 `AudienceProfile` 与 4 类人群画像（关注爽点、口吻称呼、表达禁忌），显式注入渠道文案 Prompt 并通过 `/api/metadata` 与 `scripts/build_pages.py` 暴露；[analyze_prompt.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/prompts/analyze_prompt.py) 与 [comic_prompt.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/prompts/comic_prompt.py) 保持人群中性。
- **离线演示模式人群差异化**（[sample_data.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/sample_data.py)、[app.js](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/app.js)）：新增 `_apply_audience_tone` 与静态端 `applyStaticAudienceTone`，按所选人群动态区分私域社群、小红书、公众号与策略说明语气和称呼。
- **客群选择迁至第 03 步并升级缓存**（[index.html](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/index.html)、[styles.css](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/styles.css)、[app.js](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/app.js)）：从第 01 步移除客群下拉框，迁入第 03 步 `.copy-control-card` 与触发场景并列；`state.copyCache` 缓存键升级为 `stageId:scenarioId:audience`，已生成组合秒切，未生成组合确认后局部重跑 `runCopy`。
- **补充测试**（[test_schemas_and_rules.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/tests/test_schemas_and_rules.py)、[test_api.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/tests/test_api.py)）：新增 `test_audience_profile_injection_and_mock_differentiation` 与 `/api/metadata` `audience_profiles` 断言。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功重建 `docs/`。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v --basetemp=.pytest_tmp` 共 33 项测试全部通过（全程未调用外部 API）。

## 2026-12-11 更新模型设置页默认预设模型

### 改动原因
- 更新模型配置弹窗中的常用默认模型名称。

### 改动内容
- 将 [index.html](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/index.html) 中 OpenAI 预设模型更新为 `gpt-6.1-terra`，DeepSeek 预设模型与输入框占位符更新为 `deepseek-flash`。
- 将 [config.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/config.py) 的默认 `LLM_MODEL` 回退值更新为 `deepseek-flash`，并同步更新 [test_api.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/tests/test_api.py) 断言与 `docs/` 静态包。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功重建 `docs/`。
- 运行 `python -m pytest tests -v --basetemp=.pytest_tmp` 共 32 项测试全部通过。

## 2026-12-11 忽略 .env 与 .env.example 并推送至 GitHub

### 改动原因
- 按要求在推送前将 `.env.example` 加入 `.gitignore` 并从 Git 跟踪索引中移除，确保本地 `.env` 与 `.env.example` 均不会被提交到远程仓库。

### 改动内容
- 回滚基线为提交 `7443311`。
- 在 `.gitignore` 补充 `.env.example`，并执行 `git rm --cached .env.example` 取消跟踪（本地文件保留）。

### 测试与检查结果
- 运行 `python -m pytest tests -v` 共 32 项全部通过。
- 执行 `git check-ignore -v .env .env.example` 确认两文件均命中 `.gitignore`。

## 2026-12-11 合并第 03 步场景操作单卡并将策略说明改为浅色弹窗

### 改动原因
- 此前第 03 步顶部「当前目标」条与下方「触发场景」条拆成两张卡片，存在状态标签冲突、多余「切换目标」入口干扰理解以及「按此场景生成文案」按钮与场景胶囊跨行割裂的问题；同时内联展开的深色策略说明抽屉会挤压页面并显突兀。

### 改动内容
- 回滚基线为提交 `efa777f`。
- **合并为单张控制卡**（[index.html](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/index.html)、[styles.css](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/styles.css)、[app.js](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/app.js)）：
  - 移除多余的「切换目标」按钮（`#btn-switch-stage`），将原 `.pane-bar` 与 `#copy-scenario-bar` 合并为 `.copy-control-card`。
  - 第一行左侧改为不可点击的排版层级标题（浅灰小字「当前阶段」配加粗大号黑字大阶段名 + 右侧细竖线分隔），后接细分场景胶囊与紧邻其后的「按此场景生成文案 / 重生成」按钮；右侧保留「策略说明」与「导出 Markdown」；第二行展示当前选中场景的触发时机、状态与核心指标。
- **策略说明浅色弹窗**（[index.html](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/index.html)、[styles.css](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/styles.css)、[app.js](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/app.js)）：
  - 移除原深色内联展开抽屉 `#copy-strategy-drawer`，改为白底浅色弹窗 `#strategy-modal`，展示当前大阶段与细分场景、叙事断点与载体策略以及浅灰卡片形式的 4 步 CTA 转化路径，支持点击遮罩、关闭按钮与 `Esc` 退出。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功重建 `docs/`。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v --basetemp=.pytest_tmp` 共 32 项测试全部通过（全程未调用外部 API）。

## 2026-12-11 将细分触发场景迁至第 03 步并增加本地缓存复用

### 改动原因
- 此前细分触发场景放在第 01 步，切换小触发场景需要退回首页并重跑小说拆解与漫画分镜；实际上小说拆解和漫画分镜跨场景通用，只需要按触发场景局部生成第 03 步渠道文案。

### 改动内容
- 回滚基线为提交 `7ad0763`。
- **第 01 步做减法**（[index.html](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/index.html)、[app.js](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/app.js)）：移除第 01 步右侧参数栏的 `#sub-scenario-chips` 与 `#sub-scenario-meta`，只保留 3 个 CRM 大阶段、渠道、客群与福利设置；第 02 步 `#hook-stage-tag` 同步精简为大阶段标签。
- **第 03 步触发场景切换与本地缓存**（[index.html](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/index.html)、[styles.css](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/styles.css)、[app.js](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/app.js)）：
  - 在 `#pane-copy` 新增 `#copy-scenario-bar` 展示当前大阶段下的全部小触发场景及触发时机/状态/指标，已生成场景带绿色圆点 `.chip-dot`。
  - 新增 `state.copyCache`（按 `stageId:scenarioId` 缓存）：点击已生成场景直接秒切，不发请求；点击未生成场景先展示该场景信息并将右侧按钮高亮为「按此场景生成文案」，确认点击后只重跑 `runCopy`，复用已有拆解与漫画成图。
  - `exportShareHtml` 与快照恢复逻辑同步支持 `copyCache`。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功重建 `docs/`。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v --basetemp=.pytest_tmp` 共 32 项测试全部通过（全程未调用外部 API）。

## 2026-12-11 将第 02 步下一步按钮上移至紧凑吸顶操作栏

### 改动原因
- 第 02 步「剧情策划」与「视觉分镜」的生成及跳转按钮此前压在整页最底部，长分镜或长策划页下需要反复滚到底部才能点击下一步。

### 改动内容
- 回滚基线为提交 `9aabb6c`。
- **操作栏上移与紧凑吸顶**（[index.html](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/index.html)、[styles.css](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/styles.css)、[app.js](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/app.js)）：
  - 移除 `#view-plan` 两个子页底部的 `.dock`，将「返回素材 / 跳过分镜，直出文案 / 生成视觉分镜」和「返回剧情策划 / 生成渠道内容」收进顶部 `.plan-subbar` 右侧，随 `setPlanPane` 自动切换。
  - `.plan-subbar` 与 `.output-bar` 设为紧凑吸顶栏（紧贴 56px 顶部导航，单行紧凑 `btn-sm` 样式，不额外增加页面高度），同步将内部粘性列（`.hook-block`、`.channel-nav`、`.device-wrap`）的 `top` 从 `76px` 调整为 `110px`，防止滚动时内容被顶部栏遮挡；在 `<= 960px` 小屏下自动取消吸顶，避免挤占视口。
  - 第 01 步素材页保持现状。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功重建 `docs/`。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v --basetemp=.pytest_tmp` 共 32 项测试全部通过（全程未调用外部 API）。

## 2026-12-11 提速分镜生成、强化情绪防剧透并优化社群话术

### 改动原因
- 剧情策划跳转视觉分镜时，模型逐格重复抄写角色外貌锚点导致输出耗时较长；分镜卡片上「延续第 1 格角色」角标冗余；私域社群演示话术偏公告通知腔且存在剧透；解析与生成阶段缺少统一的情绪点抓取与防剧透红线。

### 改动内容
- 回滚基线为提交 `180386e`。
- **分镜 Prompt 精简提速**（[comic_prompt.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/prompts/comic_prompt.py)）：去掉 `panels[].image_prompt` 中逐格重复的角色外貌锚点、`visual_style` 套话和 `no text` 模板重复（统一由 `backend/image_service.py` 在生图时自动拼接），同时收紧 `story_arc_summary`、`consistency_strategy` 与 `action_description` 长度要求，降低输出耗时和 JSON 截断率。
- **全链路情绪点拆解与防剧透红线**（[analyze_prompt.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/prompts/analyze_prompt.py)、[comic_prompt.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/prompts/comic_prompt.py)、[copy_prompt.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/prompts/copy_prompt.py)）：在解析、分镜与文案三套提示词中明确先抓情绪拐点与冲突升级节点，严禁提前泄露最终结局、真凶身份、关键底牌或反杀收尾。
- **私域社群话术自然化**（[crm_rules.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/crm_rules.py)、[copy_prompt.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/prompts/copy_prompt.py)、[sample_data.py](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/backend/sample_data.py)）：`wechat_group` 改为真实书友群自发安利、情绪共鸣与悬念讨论口吻，禁用「各位书友注意」「点击下方小程序」等公告腔，并同步重写 4 组演示话术。
- **视觉分镜界面精简**（[app.js](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/app.js)）：移除分镜卡片画布上的「定妆参考格」与「延续第 1 格角色」角标。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功重建 `docs/`。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v --basetemp=.pytest_tmp` 共 32 项测试全部通过（全程未调用外部 API）。

## 2026-12-10 将漫画分镜前移至「02 策划与视觉」，第 03 步聚焦纯渠道产出

### 改动原因
- 漫画分镜属于全渠道复用的视觉素材资产，不能单独作为对外传播内容；将其与渠道内容并列放在第 03 步产出页会模糊主次关系，而塞进渠道内容里又会拉长页面影响核心文案与真机预览阅读。

### 改动内容
- 回滚基线为提交 `31e053a`。
- **重新划分三步向导职责**（[index.html](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/index.html)、[styles.css](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/styles.css)、[app.js](file:///G:/AAA%20Studying%20Material/硕士/MKT6013/Project2/frontend/app.js)）：
  - 顶部导航第 02 步调整为 `02 策划与视觉`，第 03 步调整为 `03 渠道产出`。
  - `#view-plan` 顶部新增 `.plan-subbar` 两段子切换（`剧情策划` 与 `视觉分镜`），由 `setPlanPane` 驱动：
    - **剧情策划子页**（`#plan-pane-strategy`）：主按钮改为 `生成视觉分镜`（留在第 02 步并自动切到视觉分镜子页），副按钮为 `跳过分镜，直接生成渠道内容`。
    - **视觉分镜子页**（`#plan-pane-comic`）：承接原第 03 步漫画分镜、角色设定抽屉、漫画成图与条漫拼版模块，底部主按钮为 `生成渠道内容并进入产出页`。
  - `#view-output` 移除原并列双 Tab，默认直接展示 `#pane-copy` 渠道内容；顶栏提供 `管理视觉分镜`（`#btn-goto-comic-from-output`）、`返回策划` 与 `导出分享 HTML`。
  - 在真机预览下方新增未出图轻提示 `#device-visual-hint`（`hasGeneratedComicImages` 判定），尚未生成分镜或尚未出图时提示并支持一键跳回 `02 策划与视觉` 的视觉分镜子页。
  - 更新 `exportShareHtml` 与快照恢复逻辑，保留 `planPane` 与 `activeView` 状态以兼容单文件离线分享。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功重建 `docs/`（含 `docs/share.html`）。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v --basetemp=.pytest_tmp` 共 32 项测试全部通过（全程未调用外部 API）。

## 2026-12-09 细化 CRM 触达细分场景、全触点复用漫画图与渠道成品配图导出

### 改动原因
- `01 素材` 触达目标仅有 3 个大阶段，缺乏触发时机与用户细分状态区分；同时已生成的 3 到 5 格漫画图仅用于拉新与社群，App Push、站内弹窗、章末引导等高转化触点仍缺少视觉复用与成品配图导出能力。

### 改动内容
- 回滚基线为提交 `7898d7c`。
- **CRM 细分人群与触发场景**：
  - 在 `backend/crm_rules.py` 新增 `CRMSubScenario` 与 `CRM_SUB_SCENARIOS`，为三大阶段共补充 8 个典型触达场景（含触发时机、用户状态、策略侧重与核心指标），并通过 `/api/metadata` 与 `scripts/build_pages.py` 暴露。
  - 在 `backend/schemas.py`、`backend/prompts/` 与 `backend/sample_data.py` 透传 `crm_sub_scenario` 并写入提示词及离线演示理由中。
  - 在 `frontend/index.html`、`frontend/styles.css` 与 `frontend/app.js` 的 `01 素材` 新增阶段联动的 `#sub-scenario-chips` 与 `#sub-scenario-meta` 展示，并在 `02 策划` 与 `03 渠道内容` 标签同步显示当前细分场景。
- **全触点漫画图复用与成品导出**：
  - 在 `frontend/app.js` 与 `frontend/styles.css` 为 `App Push` 增加右侧漫画缩略图（`.notif-rich` / `.notif-thumb`）、为 `站内弹窗` 增加顶部漫画视觉头图（`.inapp-hero`）、为 `章末引导` 增加下章名场面剧透图（`.read-card-hero`）。
  - 在手机预览下方新增 `#device-visual-bar`：非短信渠道支持按渠道单独切换配图格号（`#device-panel-picker`），并可通过 `#btn-export-channel-img`（HTML5 `<canvas>` 离线合成带品牌角标与大字标题的 9:12 / 16:9 / 1:1 PNG 成品配图）直接下载。
  - 补充修复了初测发现的 `getPanelImageUrl` 缺失问题并同步重建 `docs/`。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功重建 `docs/`（含 `docs/share.html`）。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v --basetemp=.pytest_tmp` 共 32 项测试全部通过。
- 浏览器演示模式初测确认 `01 素材` 与 `02 策划` 细分场景切换与透传正常；补回 `getPanelImageUrl` 后，因 C 盘可用空间为 0 GB 导致浏览器代理无法落盘二次复核消息与截图。

## 2026-12-09 修复中文引号导致的 JSON 解析失败与分镜 max_tokens 放宽

### 改动原因
- 真实调用 DeepSeek 时，剧情摘录或人物对话中的未转义双引号会触发 `Expecting ',' delimiter`，且多格分镜生成 `max_tokens=2200` 偏紧，容易引起截断报错。

### 改动内容
- 回滚基线为提交 `2ee304f`。
- 在 `backend/llm_client.py` 的 `parse_and_validate` 增加 `_escape_inner_quotes` 与尾逗号清理容错：当 `json.loads` 失败时自动修复字符串内部未转义英文双引号与多余逗号，减少结构修复重试失败。
- 在 `backend/main.py` 放宽解析与分镜生成的 `max_tokens` 上限（分析 `2400`、全部分镜 `3600`），避免多格长 Prompt 被提前截断。
- 在 `tests/test_llm_client.py` 新增 `test_parse_and_validate_repairs_unescaped_quotes_and_trailing_commas` 回归测试。

### 测试与检查结果
- 运行 `python -m pytest tests -v` 共 31 项测试全部通过。

## 2026-12-09 支持在运行页面导出含已生成图片的分享 HTML

### 改动原因
- 用户在后台已跑出真实分镜图片和文案，需要直接从当前运行页面导出一个包含本次生成图片、拼版长图和渠道文案的独立 HTML 文件发给组员预览。

### 改动内容
- 回滚基线为提交 `0c474e1`。
- 在 `frontend/index.html` 的 `03 产出` 顶栏新增“导出分享 HTML”按钮（`#btn-export-html`），并在 `frontend/styles.css` 补充 `.output-bar-actions` 布局。
- 在 `frontend/app.js` 新增 `exportShareHtml`、`urlToDataUrl` 与 `init()` 快照恢复逻辑：点击导出时把当前 `comicResult` 中各格已生成的图片 URL 与 `stitchedImageUrl` 转为 Base64 Data URI，并连同当前 `analysis`、`copyResult`、表单输入及页面样式脚本内联打包成独立 `.html` 下载；组员双击打开后自动恢复并直达 `03 产出` 展示本次实图与文案。
- 同步更新 `tests/test_pages_build.py` 断言并运行 `python scripts/build_pages.py` 更新 `docs/`。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功构建 `docs/`（含 `docs/share.html`）。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v` 共 30 项测试全部通过。

## 2026-12-09 新增单文件 HTML 离线分享导出（docs/share.html）

### 改动原因
- 组员在本地无需安装 Python 或启动任何服务端，直接双击单个 HTML 文件即可在浏览器打开完整三步离线演示。

### 改动内容
- 回滚基线为提交 `3c64f78`。
- 在 `scripts/build_pages.py` 新增 `build_single_file_html`，将 `frontend/styles.css`、`static_data.js`、`frontend/app.js` 与 Base64 编码的 `frontend/tomato-icon.webp` 全部内联进单个 `docs/share.html`（并对内联脚本中的 `</script>` 做安全转义）。
- 在 `frontend/app.js` 的 `appIconUrl()` 优先读取 `window.__STATIC_APP_ICON__`，保证单文件模式下的顶栏、App Push、短信与私域社群小程序图标均可离线显示。
- 更新 `tests/test_pages_build.py` 校验 `share.html` 自包含完整性并重新生成 `docs/`。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功生成 `docs/share.html`（约 413 KB）。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v` 共 30 项测试全部通过。

## 2026-12-09 私域社群直接配图展示、内容规格迁至策划页与去除视频时长表述

### 改动原因
- 私域社群预览在未生成实图时显示“建议随群消息附带…”说明文字而非图片；“内容规格”（画面风格与分镜格数）放在 `01 素材` 页需要用户在剧情解析前盲选，且本工具实际产出为漫画分镜图而非真实成片视频，“视频时长 / 约30/45/60秒”表述与实际产出不符。

### 改动内容
- 回滚基线为提交 `6f01cd7`。
- **内容规格迁移至 02 策划页**：从 `frontend/index.html` 的 `01 素材` 移除“内容规格”分组，并在 `02 策划` 底部生成栏上方新增 `.plan-spec-bar`；`frontend/app.js` 在 `fillSample` 重置为自动匹配，在 `renderPlan` 自动预选 AI 给出的 `suggested_visual_style`，用户核对看点与钩子后再微调画风与格数直接触发生成。
- **清除视频时长表述**：将 `frontend/app.js` `renderPanelSeg` 按钮改为纯格数 `3 格` / `4 格` / `5 格`，移除 `frontend/index.html`、`frontend/app.js`、`backend/crm_rules.py`、`backend/prompts/copy_prompt.py` 与 `backend/sample_data.py` 中的 `视频时长`、`视频参考时长` 与 `estimated_duration` 字段。
- **私域社群直接渲染配图气泡**：在 `frontend/app.js` 新增 `resolveGroupPanel` 自动定位文案建议的分镜格号（如第 3 格或第 4 格）；在 `renderDevice` 中，已生成实图时直接渲染可点击灯箱放大的图片气泡，未出图时直接通过 `buildStaticPanelSvgDataUrl` 渲染该格对应的可视化分镜图片卡片（点击跳转至“漫画分镜”页生成实图），移除虚线文字提示框；同步在 `frontend/styles.css` 补充 `.grp-img-btn` 与 `.plan-spec-bar` 样式。
- 重新执行 `scripts/build_pages.py` 同步构建 `docs/` 静态分享版。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功构建 `docs/` 静态包。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v` 共 30 项测试全部通过（全量基于本地 Mock 与离线环境）。
- 在 `http://127.0.0.1:8769/`（`1440×900`）严格采用演示模式完成浏览器复核，确认 `01 素材` 不含规格控件且无时长文案、`02 策划` `.plan-spec-bar` 自动选中推荐画风并正常切换格数、`03 私域社群` 直接渲染第 4 格分镜图卡片且点击可跳转漫画分镜面板，零控制台报错。

## 2026-12-09 DeepSeek API 降本优化（输入缓存与输出精简）及番茄小说图标替换

### 改动原因
- 降低文本生成环节（`analyze` / `comic` / `copy`）的重复上下文输入与冗余输出 Token 消耗，并将界面及真机预览中的全套 App 图标替换为项目根目录提供的番茄小说图标 `image.webp`。

### 改动内容
- 回滚基线为提交 `06bb7ef`。
- **Token 精简与缓存优化**：
  - 在 `backend/schemas.py` 与 `frontend/app.js` 为 `GenerateComicRequest` 新增可选 `chapter_summary` 字段；在 `backend/llm_client.py` 与 `backend/main.py` 增加并传入分环节 `max_tokens` 上限（分析 `1800`、全部分镜 `2200`、单格重写 `800`、渠道内容 `2000`）。
  - 更新 `backend/prompts/analyze_prompt.py`：将 `【小说正文】` 前置到配置参数之前以提升 DeepSeek 前缀缓存命中率，并收紧 `chapter_summary`、`reason` 与 `why_fit_crm` 字数约束。
  - 更新 `backend/prompts/comic_prompt.py`：移除 Schema 中逐格重复生成的 `negative_prompt` 字段（改由后端 `PanelLLMOutput` 默认值统一填充）；分镜脚本生成改为使用 `chapter_summary` 与爽点原文摘录替代每次全量重传 6000 字原文（仅在无摘要与摘录时兜底附带 800 字）；单格重写剔除非目标格的 `image_prompt`、`negative_prompt` 与 `phase2_spec`，仅保留剧情衔接字段，并前置不可变上下文。
  - 更新 `backend/prompts/copy_prompt.py`：精简切入方案与爽点序列化字段，限定 `strategy_rationale` 篇幅，并要求 `douyin` 的 `body` 字段直接留空字符串 `""`（由后端根据 `video_segments` 自动串联，避免双倍口播输出）。
- **番茄小说图标替换**：
  - 将 `image.webp` 复制为 `frontend/tomato-icon.webp`，在 `scripts/build_pages.py` 同步复制并重写 `docs/tomato-icon.webp` 引用路径。
  - 更新 `frontend/index.html`、`frontend/styles.css` 与 `frontend/app.js`：补充浏览器页签 `<link rel="icon">`，替换顶部 `.brand-mark` 图标、App Push 通知图标、短信发送方头像、私域社群小程序角标及默认信息流卡片头像为番茄小说图标。
- 在 `tests/test_pages_build.py` 与 `tests/test_llm_client.py` 补充图标打包与提示词精简回归断言。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功构建 `docs/` 静态包（含 `docs/tomato-icon.webp`）。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v` 共 30 项测试全部通过（全程未调用外部实时 API）。
- 在 `http://127.0.0.1:8769/`（`1440×900`）仅采用演示模式完成浏览器复核，确认 `/static/tomato-icon.webp` 返回 HTTP 200，顶栏品牌图标及 App Push、短信、私域社群小程序图标均正常显示，零控制台报错与零失败请求。

## 2026-12-09 策划页排版修复、默认首图参考锁定、App Push 样式补全与番茄小说品牌适配

### 改动原因
- `02 策划` 页人物卡片因 `white-space: nowrap` 与缺少 `min-width: 0` 导致长描述截断溢出；漫画生图需统一固定参考首格定妆图，去掉关闭参考开关；App Push 预览缺失锁屏样式导致白底无样式且显示不全；全站品牌需面向番茄小说重构，并消除 `03 渠道内容` 顶栏阶段切换与 `01 素材` 触达目标的交互重合。

### 改动内容
- 回滚基线为提交 `f87b10c`。
- 修复 `frontend/styles.css` 中 `.cast-horizontal li`（增加 `minmax(0, 1fr)` 与 `align-items: start`）、`.cast-horizontal li > div`（`min-width: 0`）、`.cast-line`（移除单行省略，改为多行换行展示）及 `.conflict-text`，消除策划页人物介绍截断溢出。
- 在 `frontend/index.html` 与 `frontend/app.js` 移除 `#chk-ref-consistency` 复选框，`runComicImages` 固定传递 `use_reference_consistency: true`，并在未出图状态栏显式提示“默认参考首格定妆图”。
- 在 `frontend/styles.css` 补全 `.scr-lock`、`.lock-time`、`.lock-date` 与 `.notif` 系列样式解决 App Push 锁屏预览显示不全问题；同步将主导航、短信签名、App Push、公众号、社群及条漫拼版副标题等全链路品牌标识统一替换为“番茄小说”（保持原有福利权益预设与解锁话术结构）。
- 将 `03 渠道内容` 顶栏原 `#copy-stage-seg` 三阶段切换替换为只读当前目标徽章 `#copy-stage-badge` 与“切换目标”按钮 `#btn-switch-stage`（点击跳回 `01 素材` 重新选定目标策划），保证三步策略一致。
- 同步更新 `tests/test_api.py` 与 `tests/test_schemas_and_rules.py` 品牌断言并重新生成 `docs/` 静态包。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功构建 `docs/` 静态包。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v` 共 29 项测试全部通过（全程未调用外部实时 API）。
- 在 `http://127.0.0.1:8769/`（`1440×900`）严格采用演示模式完成浏览器复核，确认人物卡无截断、App Push 锁屏样式与全文展示正常、“当前目标 · 沉睡召回”与“切换目标”跳回 01 素材正常，零控制台报错。

## 2026-12-09 流式逐格实时出图与全格并发优化

### 改动原因
- 此前批量生图需等待全部格数完成并拼版后一次性返回，且取消“首格参考图一致”时第 1 格仍会阻塞其余格起跑，前端全屏遮罩也会阻塞查看已出画格。

### 改动内容
- 回滚基线为提交 `0df4b12`。
- 更新 `backend/image_service.py`：新增 `iter_generate_comic_images` 与 `iter_demo_comic_images` 异步事件流生成器，保留 `generate_comic_images` 同步汇总接口兼容；开启首格参考且使用 `gpt-image-*` 时第 1 格完成后立即推送并展示，随后其余格以 `asyncio.Semaphore(5)` 并发并通过 `asyncio.as_completed` 出一张推一张；取消勾选首格参考或使用非参考模型时第 1 格至末格同时并发起跑；全部完成后在后台线程完成 Pillow 条漫拼版。
- 更新 `backend/main.py`：新增 `POST /api/generate/comic-images/stream` 与 `POST /api/demo/comic-images/stream`（`application/x-ndjson`），实时推送 `batch_started`、`panel_started`、`panel_done`、`panel_failed`、`stitching` 与 `completed` 事件。
- 更新 `frontend/styles.css` 与 `frontend/app.js`：新增流式请求解析器 `apiPostStream`、分镜卡片内联加载态（`.frame-loading` / `.frame-loading.is-waiting`）与实时进度条状态，去掉出图期间全屏遮罩阻塞，每完成一格立即刷新分镜画面与渠道真机预览。
- 同步重新打包 `docs/` 静态分享版，并在 `tests/test_image_service.py` 与 `tests/test_api.py` 补充全格并发、乱序完成流式顺序与 NDJSON 流式接口测试。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功构建 `docs/` 静态包。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v` 共 29 项测试全部通过（全量采用本地 Mock 与离线测试，未调用任何外部实时 API）。
- 在 `http://127.0.0.1:8769/`（`1440×900`）仅使用离线演示模式完成浏览器复核，确认开启与取消“首格参考图保持画风一致”两种模式下 `/api/demo/comic-images/stream` 均返回 HTTP 200、无全屏遮罩阻塞、长图灯箱正常打开关闭、零控制台报错且无横向溢出。

## 2026-12-09 真实接口实测与生图模型校验修复

### 改动原因
- 在真实 `.env`（DeepSeek 文本模型与 OpenAI 中转生图接口）全流程测试中，发现两项待改进问题：一是 `test_image_connection` 在 `/models/{model}` 返回 404 后回退 `/models` 列表时未核对目标模型是否在可用列表中，导致配置不支持的模型时测试连接误报通过；二是异步 `AsyncOpenAI` 客户端未在请求结束后显式关闭，在 `TestClient` 退出时触发 `Event loop is closed` 清理警告。

### 改动内容
- 在 `backend/llm_client.py` 新增 `_close_client` 并在 `generate_structured`、`test_connection` 与 `test_image_connection` 的 `finally` 块中统一释放客户端；同步完善 `test_image_connection` 的 404 回退逻辑，当 `/models` 列表非空且不包含目标 `settings.model` 时返回 HTTP 400 并列出可用模型。
- 在 `backend/image_service.py` 的 `generate_comic_images` 的 `finally` 块中补充 `_close_client(client)` 资源清理。
- 在 `tests/test_llm_client.py` 补充 `/models` 列表不含目标模型时的报错断言。

### 测试与检查结果
- 运行 `python -m pytest tests -v` 共 27 项测试全部通过。
- 完成真实接口全流程实测：`deepseek-flash` 跑通 `/api/config/test`、`/api/analyze`、`/api/generate/comic` 与 `/api/generate/copy`；`gpt-image-2.5` 跑通 `/api/image/config/test`（2.13 秒）与 `/api/generate/comic-images`（308.92 秒），3 格分镜全部成功（`reference_edit` 首格参考图联绘生效，输出 `panel_1.png` 1254×1254、`panel_2.png` 1672×941、`panel_3.png` 1254×1254 及条漫拼版 `strip.png` 1024×2912），清理警告已消除。

## 2026-12-09 接入 Phase 2 OpenAI 生图、参考图联绘与条漫自动拼版

### 改动原因
- 此前 `POST /api/generate/comic-images` 仅返回 HTTP 501 预留响应，03 产出页“漫画分镜”仅展示文字脚本与生图 Prompt，无法直接调用 OpenAI 生图模型出图、保持人物画风一致或拼版导出长图。

### 改动内容
- 回滚基线为提交 `7c9dad5`。
- 在 `requirements.txt` 增加 `Pillow>=10.0.0`，并在 `backend/schemas.py` 扩展 `Phase2ImageSlot`（支持 `generated` / `failed` 状态、`revised_prompt`、`consistency_mode` 与 `error`）、`GenerateComicImagesRequest`（支持 `comic_title`、`batch_id`、`target_panel_indices`、`use_reference_consistency`、`stitch_strip`、`overlay_captions`）及 `GenerateComicImagesResponse`。
- 新增 `backend/image_service.py`：实现模型参数规范化（区分 `gpt-image-1` / `gpt-image-1.5` 与 `dall-e-3`，避免向 `gpt-image-*` 传递 `response_format` 报错）、第 1 格定妆先行生图 + 后续格 `images.edit` 参考图一致性联绘（不支持 `/v1/images/edits` 的代理自动回退 `images.generate`）、单格局部重绘复用 `batch_id`、单格失败隔离与首格鉴权/配额快速失败、Pillow 中文台词叠字与竖版条漫长图拼版（`outputs/comics/{batch_id}/`），以及离线演示渲染函数 `generate_demo_comic_images`。
- 更新 `backend/main.py`：将 `GET /api/health` 的 `phase` 升级为 `phase2`，将 `POST /api/generate/comic-images` 接入真实 `generate_comic_images` 执行流程，新增 `POST /api/demo/comic-images` 离线成图预览接口与防路径穿越的 `GET /outputs/comics/{batch_id}/{filename}` 图片托管路由。
- 更新 `frontend/index.html`、`frontend/styles.css` 与 `frontend/app.js`：设置弹窗“生图模型”标签页新增 `OpenAI gpt-image-1.5` 预设与 `auto` 质量选项；“漫画分镜”新增成图控制栏（一键批量出图、首格参考图一致性开关、单格生成/重绘、Prompt 文本框在线微调、原图下载与条漫拼版灯箱预览）；“渠道内容”中抖音短视频、小红书滑卡、微信公众号插槽与微信群配图自动联动展示已生成的分镜图片；同步在静态分享模式中补充客户端 SVG 预览图生成。
- 同步重新打包 `docs/` 静态分享版，新增 `tests/test_image_service.py` 并更新 `tests/test_api.py`。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功构建 `docs/` 静态包。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v` 共 27 项测试全部通过（包含 `test_image_service.py` 新增 7 项单元测试与 `test_api.py` 的生图端到端接口测试）。
- 在 `http://127.0.0.1:8769/`（`1440×900`）完成真实浏览器端到端复核：确认“生图模型”设置预设完整、演示模式生成 4 格预览图与 `strip.png` 拼版长图、单格重绘正常刷新、灯箱查看长图清晰、切换“渠道内容”后抖音/小红书/微信公众号均正常加载对应分镜图片，零控制台报错、零失败请求且无横向布局溢出。本次未填入真实外部 OpenAI API Key 进行线上扣费实测。

## 2026-12-08 补充 OpenAI 文本预设与 Phase 2 生图接口配置入口

### 改动原因
- 设置弹窗的快捷预设中缺少 OpenAI 选项，同时后期 Phase 2 生图接口尚无服务端配置与前端预留入口。

### 改动内容
- 回滚基线为提交 `c260f34`。
- 在 `frontend/index.html`、`frontend/styles.css` 与 `frontend/app.js` 将设置弹窗改为“文本脚本模型”和“生图接口（Phase 2 预留）”双标签页：文本页新增 `OpenAI` 快捷预设（`https://api.openai.com/v1`，默认模型 `gpt-6-terra`）；生图页提供 OpenAI Images 协议预设（`gpt-image-1`、`dall-e-3`、兼容代理）、URL/Model/Key 输入、画幅尺寸与质量选择器，并通过 `sessionStorage`（`novel_crm_image_override`）持久保存，支持分标签页测试连接与统一保存清空。
- 更新 `.env.example` 与 `backend/config.py`，新增 `ImageSettings` 与 `load_image_settings`（读取 `IMAGE_BASE_URL`、`IMAGE_API_KEY`、`IMAGE_MODEL`、`IMAGE_SIZE`、`IMAGE_QUALITY`、`IMAGE_TIMEOUT_SECONDS`）。
- 更新 `backend/schemas.py`、`backend/llm_client.py` 与 `backend/main.py`：新增 `ImageOverride`、`ImageConfigTestRequest`、`GenerateComicImagesRequest` 契约与 `test_image_connection`（优先校验 `/models/{model}`，若返回 404/405 则回退 `/models` 列表校验鉴权，避免测试阶段产生生图计费）；新增 `POST /api/image/config/test` 与预留接口 `POST /api/generate/comic-images`（返回 HTTP 501 提示将在 Phase 2 接入），并在 `GET /api/health` 返回非敏感默认生图配置状态。
- 同步重新打包 `docs/` 静态分享版，并在 `tests/test_llm_client.py` 与 `tests/test_api.py` 补充单元测试与接口契约测试。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功构建 `docs/` 静态包。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v` 共 20 项测试全部通过。
- 在 `http://127.0.0.1:8769/`（`1440×900`）完成设置弹窗浏览器复核：确认 `OpenAI` 预设填入 `gpt-6-terra`、“生图接口（Phase 2 预留）”标签页默认 `gpt-image-1` 与画幅/质量下拉正常、无 Key 测试弹出对应错误提示、保存后重开弹窗双页配置均保留，零控制台报错与零布局溢出。

## 2026-12-08 各平台原生内容形态重规划（八渠道重构）

### 改动原因
- 此前所有平台均沿用同构的“标题加正文”文本模板，未贴合不同平台的真实投放形态，且“内容形态”全局下拉框与分渠道产出相互冲突，公域拉新、沉睡召回中也混杂了不同载体的复合渠道。

### 改动内容
- 回滚基线为提交 `3e14e91`。
- 将 7 个渠道拆分为 8 个定位明确的原生格式渠道：公域拉新含抖音（漫剧短视频）、小红书（滑动图文笔记）、微信公众号（条漫长图文）；沉睡召回拆分原复合渠道为 App Push（锁屏短推）、短信通知（70 字纯文本短信）、私域社群（微信群配图卡）；追更转化保留站内弹窗（强转化弹窗）与章末引导话术（嵌入式追更卡）。
- 更新 `backend/crm_rules.py` 与 `backend/schemas.py`，新增 `format_label`、`media_type` 与 `VideoSegment` 结构化时间轴模型；移除 `frontend/index.html` 与入参链路中的全局 `#format-select`，在分镜格数选项上联动展示对应视频时长（3 格约30秒、4 格约45秒、5 格约60秒），并将“CRM 文案”标签更名为“渠道内容”。
- 更新 `backend/prompts/analyze_prompt.py`、`backend/prompts/copy_prompt.py`、`backend/main.py` 与 `backend/sample_data.py`，使抖音时间轴口播/花字/运镜与已确认分镜格数一致，70 字短信严格控制长度并保留签名与退订后缀，`validate_channel_copy` 扩展校验时间轴全部文本。
- 重写 `frontend/styles.css` 与 `frontend/app.js`：抖音产出配备可点击切镜的手机播放器预览及右侧分镜时间轴在线编辑（修改花字/口播保留焦点并即时同步左侧播放器），小红书增加 4 图滑卡预览，微信公众号展示正文内的 `[插入分镜]` 排版占位，短信与私域社群提供对应载体仿真预览，Markdown 导出对抖音输出结构化时间轴表格；同步补齐 `.v-sub` 与 `.v-side` 的右侧避让间距（`margin-right: 42px`）。
- 同步更新 `scripts/build_pages.py` 重新打包 `docs/` 静态分享版，并更新 `tests/test_schemas_and_rules.py`、`tests/test_api.py` 与 `tests/test_pages_build.py`。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 成功构建 `docs/` 静态包。
- 运行 `node --check frontend/app.js` 与 `node --check docs/app.js` 语法检查通过。
- 运行 `python -m pytest tests -v` 共 19 项测试全部通过。
- 在 `http://127.0.0.1:8769/`（`1440×900`）完成端到端浏览器复核，确认 Step 01 移除内容形态并展示时长与格式标签、Step 03 抖音切镜与焦点保留编辑、小红书四图卡切换、微信公众号插槽以及沉睡召回与追更转化各渠道均正常工作，零控制台报错且 `.v-sub` 与 `.v-side` 无重叠。

## 2026-12-08 精简功能排版与汇报展示优化

### 改动原因
- 优化三步界面的首屏信息密度，去除大段引导说明、开发期演示标签与 Phase 2 字样，使页面可直接用于向老师展示实际落地效果。

### 改动内容
- 回滚基线为提交 `0cc7760`。
- 精简顶部导航栏，去掉离线演示醒目标签，将模型配置与备用演示入口收进右上角设置按钮与弹窗中。
- 重构 01 素材页（`frontend/index.html`、`frontend/styles.css`），移除顶部标题与引导段落，右侧参数划分为“触达目标”和“内容规格”两组，并将阶段说明改为默认折叠的“策略说明”开关，使整页在首屏内完整展示。
- 压缩 02 策划页顶部结构，改为紧凑摘要卡、单行核心矛盾条与横向人物卡片条，去除切入点输入框的冗长标签，并将底部操作栏改为常规流式布局避免遮挡内容。
- 优化 03 产出页：分镜页将角色设定卡收成紧凑人物徽章条（点击“展开细节与锚点”可查看完整描述），同时去掉界面中的“Phase 2”开发字样；文案页默认折叠策略横幅，并调整断点使三栏渠道、手机预览与编辑区在 `1100px` 及以上宽度下保持并排显示。
- 同步调整 `frontend/app.js` 的四个折叠开关绑定与状态文案，并运行 `scripts/build_pages.py` 重新生成 `docs/` 静态包。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 同步生成 `docs/` 成功。
- 运行 `python -m pytest tests -v` 共 18 项测试全部通过，`node --check frontend/app.js` 与 `node --check docs/app.js` 均通过。
- 通过真实浏览器在 `1440×900` 与 `1100×800` 分辨率下复核全部页面、弹窗背景不透明、策划页底部操作栏无遮挡、分镜抽屉无 Phase 2 字样及三栏文案实时编辑效果，零控制台报错与零失败请求。

## 2026-12-07 新增 Windows 一键启动脚本 start.bat 并保留 GitHub 分享页

### 改动原因
- 支持组员或本机在 Windows 下直接双击 `start.bat` 启动完整版服务并自动打开浏览器，同时完整保留 `docs/` 下的 GitHub Pages 在线静态分享预览页。

### 改动内容
- 回滚基线为提交 `16d1848`。
- 增强 `run.py`，新增 `--open`、`--no-reload`、`--host` 与 `--port` 可选参数；轮询 `/api/health`（显式绕过系统代理）确认服务就绪后再打开浏览器，若目标端口已在运行则直接打开网页避免端口冲突。原有无参 `python run.py` 行为保持不变。
- 新增 `start.bat`（UTF-8 无 BOM 与 CRLF 换行），自动切换至仓库根目录并检查 Python 与核心依赖，随后执行 `run.py --open --no-reload`。
- 完整保留 `docs/` 静态分享页与 `scripts/build_pages.py`，未改动静态分享资源。
- 新增 `tests/test_launcher.py` 验证 URL 规范化、参数解析、健康检查与 `start.bat` 格式，并补充 `README.md` 与 `handoff.md` 说明。

### 测试与检查结果
- 运行 `python run.py --help` 参数说明正常输出。
- 实机启动临时服务 `python run.py --no-reload --port 8771`，确认 `/api/health` 与 `/` 均返回 HTTP 200 且内容正确。
- 运行 `python -m pytest -v` 共 18 项测试全部通过（含 `tests/test_pages_build.py` 校验 `docs/` 静态分享包完整可用）。

## 2026-12-07 Phase 1 细化：去题材限定、福利约束与文案在线编辑

### 改动原因
- 去除前端固定题材下拉框、带题材名的样章标签与偏特定题材的画风选项，避免产品看起来只能处理三类小说。
- 补齐运营福利权益配置与无福利模式下防模型编造优惠的双层检查，并支持在产出页直接修改文案和实时预览。

### 改动内容
- 回滚基线为提交 `473bd6c`。
- 前端移除题材下拉框，稿纸顶部三个演示入口改为“样章一 / 样章二 / 样章三”并新增“清空”按钮；漫画风格改为“自动匹配 / 全彩条漫 / 日系黑白 / Q版轻漫 / 厚涂插画”。
- 第一步解析接口（`backend/schemas.py`、`backend/prompts/analyze_prompt.py`、`backend/sample_data.py`、`backend/main.py`）改为自动识别 `inferred_genre` 与 `suggested_visual_style`，并在 Step 02 提供识别题材内联编辑。
- 在右侧表单增加“福利权益”配置（含无福利、前几章限免、回归赠书币、首章解锁优惠与自定义输入）；`backend/crm_rules.py` 与 `backend/prompts/copy_prompt.py` 在无福利模式下限制生成优惠词并在校验条实时标黄提醒。
- Step 03 文案页改为可编辑标题与正文，输入时保留焦点并同步刷新校验结果、左侧渠道圆点与手机端预览。
- 同步更新 `scripts/build_pages.py` 与 `docs/` 静态分享页，使其同时支持双福利切换与本地实时校验。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 重新生成 `docs/` 成功。
- 运行 `python -m pytest -v` 共 14 项全部通过，`node --check frontend/app.js`、`docs/app.js`、`docs/static_data.js` 全部通过。
- 在本地服务 `http://127.0.0.1:8769/` 通过真实浏览器验证全部三步交互、无控制台报错与零失败请求，重点验证了在线输入“限免”触发告警、手机预览同步更新且输入框不失焦。

## 2026-12-07 GitHub Pages 纯静态分享版打包

### 改动原因
- GitHub Pages 仅支持托管静态页面，无法运行 FastAPI Python 后端，需把前端与演示数据打包为独立可运行的静态版本供组员在线预览。

### 改动内容
- 回滚基线为提交 `f43006e`。
- 新增 `scripts/build_pages.py`，从 `backend/crm_rules.py` 与 `backend/sample_data.py` 导出全部三篇样章、三阶段文案和 3 至 5 格分镜数据至 `docs/static_data.js`，并将相对路径改写后的页面输出至 `docs/`（含 `.nojekyll`）。
- 在 `frontend/app.js` 增加静态模式适配器：检测到 `window.__STATIC_SHARE_DATA__` 时自动切换为“静态分享预览”状态，支持全部内置样章演示、渠道筛选、单格精修以及自定义粘贴文本兜底展示，同时不影响本地 `python run.py` 的实时后端调用。
- 新增 `tests/test_pages_build.py` 校验 `docs/` 静态包生成及相对路径完整性，并补充 `README.md` 中的 GitHub Pages 发布指引。

### 测试与检查结果
- 运行 `python scripts/build_pages.py` 生成 `docs/` 成功。
- 运行 `python -m pytest -v` 共 13 项全部通过，`node --check frontend/app.js`、`node --check docs/app.js`、`node --check docs/static_data.js` 语法检查全部通过。
- 在本地静态服务器子路径 `http://127.0.0.1:8768/docs/` 通过真实浏览器实测静态资源零 404、控制台零报错，并走通内置样章和自定义片段三步流程。

## 2026-12-07 品牌命名与文案去 AI 味优化

### 改动原因
- 优化原有英文混合命名与页面内偏模板化、机械化的文案表述，同时消除离线演示正文里固定拼接的“前3秒：”“接着更绝的是——”等僵硬结构。

### 改动内容
- 回滚基线为提交 `1f6feb8`。
- 将产品名称由“HookLab 钩子工坊”调整为“阅策 CRM”（副标题“小说分镜与用户触达工作台”），同步替换品牌书本图标与测试断言。
- 重写 `frontend/index.html` 与 `frontend/app.js` 中的标题、引导语、按钮和步骤提示，去掉“把一段小说，变成一次精准触达”“前 3 秒钩子”等套路表述，并移除抖音手机预览画面顶部的“前3秒”标记块。
- 按三篇演示小说（古言重生、都市投行、悬疑 404）分别重写 `backend/sample_data.py` 的七渠道文案模板，直接从具体剧情动作和人物对话切入，消除跨题材乱串与机械前缀，并增加按标点截断书名的 `_short_title` 辅助函数避免标题缺字。
- 同步调整 `backend/crm_rules.py`、`backend/prompts/analyze_prompt.py` 与 `backend/prompts/copy_prompt.py` 的提示词规则，要求真实模型调用时同样禁止输出结构标签词与套话。

### 测试与检查结果
- 最终修改后运行 `python -m pytest -v`，12 项测试全部通过（含新增的反机械套话断言与全样本渠道长度合规校验）；运行 `node --check frontend/app.js` 语法检查通过。
- 此前已在真实浏览器中验证改版后的三步交互与《实习生退场那天，整个投行跪求我签字》三渠道页面渲染（零控制台报错和请求失败）；随后在 `backend/sample_data.py` 补充了 `_short_title` 书名截断修复与策略说明文字调整。

## 2026-12-07 前端独立重设计

### 改动原因
- 原页面布局和配色沿用了组员 Demo（左侧栏加右侧卡片、番茄红），重新独立设计了一套页面结构与视觉体系。

### 改动内容
- 改版前基线提交为 `b043dbf`，本次仅改动 `frontend/` 下的 `index.html`、`styles.css`、`app.js`，后端接口与数据结构保持不变。
- 布局从双栏单页改为三步向导（`01 素材`、`02 策划`、`03 产出`），顶部步骤条支持回跳，未解锁的步骤不可点击。
- 视觉改为冷灰底加墨黑与靛蓝，标题采用衬线字体，用分层阴影替代冗余边框，按钮加入 0.96 按压缩放，计数数字采用等宽对齐。
- 01 素材页采用稿纸式样章编辑器，右侧把 CRM 阶段改成三节点用户旅程选择器，并实时展示对谁说、怎么选钩子、漫画停在哪。
- 02 策划页包含核心矛盾黑底引语块、按角色着色的登场人物、带进度条的爽点热度榜、可保留修改的三段式钩子时间线与底部悬浮操作栏。
- 03 产出页把漫画分镜做成漫画格样式（粗黑框、网点底、黑底台词条），角色设定卡带色板；CRM 文案采用左侧渠道列表、中间手机真机预览、右侧字段与合规校验结果的三栏布局，支持抖音、小红书、微博、锁屏推送、短信、站内弹窗、章末引导七种真机形态切换。
- 为额外字段英文键名补齐中文标签映射，并修复重新解析新小说时清空旧双轨面板视图状态的问题。

### 测试与检查结果
- 最终修改后重新运行 `python -m pytest -v`（12 项全部通过）与 `node --check frontend/app.js`（语法检查通过）。
- 此前已在真实浏览器验证三步流程、单格重写及三个 CRM 阶段七个渠道的手机预览（零控制台报错、零请求失败）。

## 2026-12-06 Phase 1 初版建成

### 初始化与基线
- 初始化本地 Git 仓库并建立主分支 `main`，完成基础 `.gitignore` 与 `README.md` 基线提交（提交记录 `c192f44`）。

### 本次新增与改动内容
- 搭建 FastAPI 后端与 OpenAI 兼容模型客户端，实现 JSON 抽取、不支持 `response_format` 时的自动降级，以及校验失败后的单次自动修复重试。
- 完成 CRM 三阶段规则模块，把公域拉新、沉睡召回与追更转化分别映射到不同投放渠道，并对 App Push 标题正文长度、站内弹窗按钮长度与广告法高风险词做确定性检查。
- 实现两步确认加双轨输出架构：第一步先输出人物、爽点打分与可编辑钩子方案，确认后再并行或分轨生成漫画分镜脚本与 CRM 文案。
- 在漫画分镜脚本中固化 `character_lock` 外貌锚点与无文字生图提示词，支持单格重写，并预留 `phase2_spec` 接口字段供 Phase 2 生图与拼版使用。
- 建成双栏网页前端，支持三题材样章填充、TXT 导入、在线模型配置测试、离线演示预览模式、CRM 阶段一键切换重生成与 JSON/Markdown 导出。

### 测试与检查结果
- 最终修改后重新运行 `python -m pytest -v`，12 项测试全部通过（包含规则校验、JSON 解析容错、三阶段离线预览及模拟真实模型接口端到端测试）。
- 运行 `node --check frontend/app.js` 语法检查通过。
- 此前已在真实浏览器中验证双栏页面排版、两步确认流程、单格重写及 CRM 阶段切换重生成，后续做了侧边栏吸顶与折叠状态保留两项微小交互优化。

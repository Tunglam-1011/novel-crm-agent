"""Prompt builder for Track A: character visual lock and structured comic storyboard."""

from __future__ import annotations

import json
from backend.crm_rules import get_stage_spec, get_sub_scenario
from backend.schemas import GenerateComicRequest


def build_comic_prompts(req: GenerateComicRequest) -> tuple[str, str]:
    """Return (system_prompt, user_prompt) for full Track A storyboard generation."""
    stage_spec = get_stage_spec(req.crm_stage)
    sub_scenario = get_sub_scenario(req.crm_stage, req.crm_sub_scenario)
    characters_json = json.dumps([c.model_dump() for c in req.characters], ensure_ascii=False)
    climaxes_compact = [
        {"id": c.id, "title": c.title, "category": c.category, "source_quote": c.source_quote}
        for c in req.selected_climaxes
    ]
    climaxes_json = json.dumps(climaxes_compact, ensure_ascii=False)
    hook_compact = {
        "name": req.selected_hook.name,
        "angle": req.selected_hook.angle,
        "opening_hook": req.selected_hook.opening_hook,
        "escalation": req.selected_hook.escalation,
        "cliffhanger": req.selected_hook.cliffhanger,
    }
    hook_json = json.dumps(hook_compact, ensure_ascii=False)

    has_quotes = any((c.source_quote or "").strip() for c in req.selected_climaxes)
    summary_text = (req.chapter_summary or "").strip()
    if summary_text:
        story_ref = summary_text
    elif has_quotes:
        story_ref = f"《{req.novel_title}》片段剧情见下方爽点原文摘录与钩子设定。"
    else:
        story_ref = req.novel_text[:800]

    system_prompt = (
        "你是资深漫画分镜导演兼 AI 绘画提示词工程师。"
        "你擅长将网文高能钩子改编成强悬念的多格条漫脚本，并通过严格锁定人物外貌描述来保障 Phase 2 生图一致性。"
        "你必须严格输出一个合法 JSON 对象，禁止输出任何多余解释。"
    )

    user_prompt = f"""请根据已确认的钩子方案和选定爽点，输出完整的【角色外观锁定表】和【{req.panel_count} 格漫画分镜脚本与生图 Prompt】。

【人物信息】
{characters_json}

【剧情摘要】
{story_ref}

【已确认钩子方案】
{hook_json}

【已选中爽点与原文摘录】
{climaxes_json}

【项目与 CRM 策略】
- 书名：{req.novel_title}
- 题材 / 客群：{req.genre} / {req.target_audience}
- 画面风格：{req.visual_style}
- 目标格数：{req.panel_count} 格
- CRM 触达阶段：{stage_spec.stage_label} · {sub_scenario.label}（触发：{sub_scenario.trigger}；视觉节奏侧重：{sub_scenario.strategy_hint}）
- 本阶段漫画断点要求：{stage_spec.comic_breakpoint_rule}

【输出 JSON Schema 要求】
{{
  "comic_title": "条漫主标题（吸睛短标题）",
  "story_arc_summary": "35字以内概括这 {req.panel_count} 格的起承转停结构",
  "consistency_strategy": "30字以内说明首格定妆参考图与角色锚点如何配合，及重点复核细节",
  "character_lock": [
    {{
      "character_name": "角色名",
      "role": "主角 / 反派 / 关键配角",
      "appearance": "固定脸型、眼型、神态与肤色描述",
      "outfit": "固定服装款式、材质与核心配饰（如大红嫁衣金线绣凤 / 黑色剪裁西装）",
      "hairstyle_accessories": "固定发型、发色与发饰细节",
      "color_palette": "角色主色调（如朱红+玄黑+鎏金）",
      "fixed_prompt_anchor": "英文或中英混合的紧凑角色外貌锚点短语，直接复用到每一格 image_prompt 中"
    }}
  ],
  "panels": [
    {{
      "panel_index": 1,
      "title": "本格标题（如：重生瞬间·建立信息差）",
      "hook_role": "本格作用（如：开场定妆 / 虚伪试探 / 当众反杀 / 悬念留白）",
      "shot_type": "景别与机位（如：正面略仰视 / 中景）",
      "emotion": "核心情绪词（2-4字，如：冷冽清醒）",
      "action_description": "画面构图、人物动作、光影与道具细节的清晰描述",
      "dialogue_caption": "后续由程序叠放在分镜底部的中文台词或旁白（限 28 字以内，精炼有张力）",
      "image_prompt": "完整生图 Prompt（包含 {req.visual_style} 风格词 + 对应人物的 fixed_prompt_anchor + 场景光影机位 + 明确写出 no text, no speech bubbles, no watermark, 无文字）"
    }}
  ]
}}

要求：
1. panels 数组长度必须严格等于 {req.panel_count}，panel_index 从 1 连续递增到 {req.panel_count}。
2. 每一格的 image_prompt 都必须显式嵌入出场角色的 fixed_prompt_anchor，且必须包含“无文字 / no text / no speech bubbles”约束，因为台词字幕会在生图阶段由程序精准叠字；无需输出 negative_prompt，由系统自动填充默认负面词。
3. 最后一格（第 {req.panel_count} 格）必须符合本阶段断点规则，停在最扣人心弦的悬念瞬间，把答案留给去小说里看。"""

    return system_prompt, user_prompt


def build_single_panel_prompts(req: GenerateComicRequest) -> tuple[str, str]:
    """Return (system_prompt, user_prompt) to rewrite one panel while keeping character locks intact."""
    assert req.single_panel_index is not None
    stage_spec = get_stage_spec(req.crm_stage)
    locks_json = json.dumps(
        [c.model_dump() for c in (req.existing_character_lock or [])],
        ensure_ascii=False,
    )
    compact_panels = []
    for p in req.existing_panels or []:
        item = {
            "panel_index": p.panel_index,
            "title": p.title,
            "hook_role": p.hook_role,
            "action_description": p.action_description,
            "dialogue_caption": p.dialogue_caption,
        }
        if p.panel_index == req.single_panel_index:
            item["image_prompt"] = p.image_prompt
        compact_panels.append(item)
    panels_json = json.dumps(compact_panels, ensure_ascii=False)
    hook_compact = {
        "name": req.selected_hook.name,
        "opening_hook": req.selected_hook.opening_hook,
        "escalation": req.selected_hook.escalation,
        "cliffhanger": req.selected_hook.cliffhanger,
    }
    hook_json = json.dumps(hook_compact, ensure_ascii=False)

    system_prompt = (
        "你是漫画分镜精修导演。现在需要单独重写指定格数的分镜脚本与生图 Prompt，"
        "同时严格保持角色外貌锁定锚点（character_lock）与前后格的剧情衔接一致。"
        "仅输出一个合法 JSON 对象。"
    )

    user_prompt = f"""【角色外貌锁定表（必须严格沿用）】
{locks_json}

【分镜剧情上下文】
{panels_json}

【已确认钩子】
{hook_json}

【精修任务与上下文】
请单独优化并重写第 {req.single_panel_index} 格分镜（总计 {req.panel_count} 格），提升画面张力、机位表现力和生图 Prompt 精准度。
- 书名与风格：{req.novel_title} / {req.visual_style}
- CRM 阶段：{stage_spec.stage_label}（{stage_spec.comic_breakpoint_rule}）

【输出 JSON Schema 要求】
{{
  "panel_index": {req.single_panel_index},
  "title": "优化后的本格标题",
  "hook_role": "本格作用",
  "shot_type": "景别与机位",
  "emotion": "核心情绪词",
  "action_description": "更具体、有画面感的动作与构图描述",
  "dialogue_caption": "精炼中文台词或旁白（限 28 字以内）",
  "image_prompt": "包含风格词、锁定角色 fixed_prompt_anchor、场景光影与 no text, no speech bubbles, no watermark, 无文字 约束的完整提示词"
}}"""

    return system_prompt, user_prompt

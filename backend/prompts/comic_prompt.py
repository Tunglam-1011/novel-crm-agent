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
        "你擅长将网文高能钩子改编成强情绪与强悬念的多格条漫脚本，通过紧凑精准的分镜描述保障生图质量与速度。"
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
  "story_arc_summary": "25字以内概括这 {req.panel_count} 格的情绪与悬念节奏",
  "consistency_strategy": "20字以内说明首格定妆参考重点",
  "character_lock": [
    {{
      "character_name": "角色名",
      "role": "主角 / 反派 / 关键配角",
      "appearance": "固定脸型、眼型、神态与肤色",
      "outfit": "固定服装款式、材质与核心配饰",
      "hairstyle_accessories": "固定发型、发色与发饰细节",
      "color_palette": "角色主色调（如朱红+玄黑+鎏金）",
      "fixed_prompt_anchor": "紧凑的角色外貌英文锚点短语（20词以内），供生图管线统一拼接"
    }}
  ],
  "panels": [
    {{
      "panel_index": 1,
      "title": "本格标题（如：红烛醒来·冷眼看茶）",
      "hook_role": "本格作用（如：开场破局 / 试探压迫 / 冲突爆发 / 悬念留白）",
      "shot_type": "景别与机位（如：正面仰视 / 特写）",
      "emotion": "核心情绪词（2-4字，如：冷冽清醒）",
      "action_description": "25-45字精准描写画面构图、人物动作、光影与关键道具",
      "dialogue_caption": "叠放在分镜底部的中文台词或旁白（限 24 字以内，精炼有张力）",
      "image_prompt": "仅写本格画面构图、出场角色动作表情、景别光影与环境细节（35-65字/词，不要重复抄写 fixed_prompt_anchor、画风词或 no text 等负面约束，系统会自动拼接）"
    }}
  ]
}}

要求：
1. panels 数组长度必须严格等于 {req.panel_count}，panel_index 从 1 连续递增到 {req.panel_count}。
2. 为了兼顾出图速度与一致性，image_prompt 只需聚焦本格的镜头构图与动作神态，无需重复粘贴角色外貌锚点与无文字约束（生图阶段会自动注入）。
3. 防剧透红线：严禁提前画穿最终结局、真凶或底牌揭晓结果；最后一格（第 {req.panel_count} 格）必须符合本阶段断点规则，定格在冲突爆发或悬念峰值前的一秒，把答案留给去小说里看。"""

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

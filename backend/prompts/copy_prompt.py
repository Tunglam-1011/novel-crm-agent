"""Prompt builder for Track B: CRM stage-specific native multi-channel content."""

from __future__ import annotations

import json
from typing import List

from backend.crm_rules import (
    ChannelSpec,
    estimate_video_duration,
    get_audience_profile,
    get_stage_spec,
    get_sub_scenario,
    is_no_offer,
)
from backend.schemas import GenerateCopyRequest


def build_copy_prompts(
    req: GenerateCopyRequest,
    channel_specs: List[ChannelSpec],
) -> tuple[str, str]:
    """Return (system_prompt, user_prompt) for Track B CRM native-format generation."""
    stage_spec = get_stage_spec(req.crm_stage)
    sub_scenario = get_sub_scenario(req.crm_stage, req.crm_sub_scenario)
    audience_profile = get_audience_profile(req.target_audience)
    hook_compact = {
        "name": req.selected_hook.name,
        "angle": req.selected_hook.angle,
        "opening_hook": req.selected_hook.opening_hook,
        "escalation": req.selected_hook.escalation,
        "cliffhanger": req.selected_hook.cliffhanger,
    }
    climaxes_compact = [
        {"title": c.title, "category": c.category, "source_quote": c.source_quote}
        for c in req.selected_climaxes
    ]
    hook_json = json.dumps(hook_compact, ensure_ascii=False)
    climaxes_json = json.dumps(climaxes_compact, ensure_ascii=False)

    if is_no_offer(req.offer_incentive):
        offer_rule = (
            "当前未配置任何活动福利。标题、正文与视频口播花字中严禁编造或提及限免、限时免费、书币、赠币、"
            "半价、折扣、领券、优惠券、立减等未授权优惠承诺，仅依靠剧情悬念、人物张力与阅读入口推动点击。"
        )
    else:
        offer_rule = (
            f"本次活动配置的福利权益为：“{req.offer_incentive}”。"
            "请将该福利自然融入文案，严禁夸大或虚构除此之外的其他折扣与赠品。"
        )

    channel_rules_text = "\n".join(
        f"- channel_id=\"{ch.channel_id}\"（{ch.channel_name} · {ch.format_label}）：{ch.description}。约束：{ch.writing_rules}；"
        f"建议 extra_fields 键：{', '.join(ch.extra_keys)}"
        for ch in channel_specs
    )

    has_douyin = any(ch.channel_id == "douyin" for ch in channel_specs)
    storyboard_hint = ""
    if has_douyin:
        if req.storyboard_panels:
            panel_lines = "\n".join(
                f"  - 第 {p.panel_index} 格《{p.title}》({p.shot_type})：动作={p.action_description}；字幕参考={p.dialogue_caption}"
                for p in req.storyboard_panels[: req.panel_count]
            )
            storyboard_hint = f"\n【分镜画面参考（供抖音漫剧时间轴对齐）】\n{panel_lines}\n"
        else:
            storyboard_hint = f"\n【抖音漫剧时间轴要求】请按 {req.panel_count} 格画面节奏拆分脚本片段。\n"

    douyin_schema_rule = (
        f"2. 当输出 douyin 时，video_segments 必须包含严格 {req.panel_count} 个片段（panel_index 1 到 {req.panel_count}），"
        "每段含 time_range、camera_audio（运镜与音效提示）、screen_text（屏幕大花字，12字内）、voiceover（自然口语配音）；"
        "douyin 的 body 请直接留空字符串 \"\"，系统会自动按片段串联口播。\n"
        if has_douyin
        else ""
    )

    system_prompt = (
        "你是番茄小说资深 CRM 增长运营专家，精通各平台原生内容载体："
        "抖音漫剧短视频时间轴脚本、小红书滑动图文笔记、微信公众号条漫长图文、"
        "App Push、70字纯文本短信、私域微信群配图卡以及站内追更转化弹窗。"
        "不同平台和不同 CRM 阶段必须写出各自原生的载体结构与语气，严禁换汤不换药。"
        "你必须严格输出一个合法 JSON 对象，禁止输出任何额外说明。"
    )

    user_prompt = f"""请基于已确认的小说切入方案，针对【{stage_spec.stage_label}】这一 CRM 阶段，为各目标渠道生成原生载体内容。

【书目与剧情素材】
- 书名：{req.novel_title}
- 识别题材：{req.genre}
- 核心矛盾：{req.core_conflict}

【目标人群画像与表达规范】
- 目标客群：{audience_profile.label}
- 关注爽点：{audience_profile.focus}
- 口吻与称呼：{audience_profile.tone}
- 表达禁忌：{audience_profile.avoid}

【已确认切入方案】
{hook_json}

【选中爽点】
{climaxes_json}
{storyboard_hint}
【CRM 阶段与活动配置】
- 分镜格数：{req.panel_count} 格
- 福利权益设置：{req.offer_incentive}
- 福利约束：{offer_rule}
- 阶段名称：{stage_spec.stage_label}（{stage_spec.stage_id}）
- 细分人群与触发时机：{sub_scenario.label}（触发：{sub_scenario.trigger}；用户状态：{sub_scenario.user_state}；转化侧重：{sub_scenario.strategy_hint}；核心指标：{sub_scenario.kpi}）
- 触达人群：{stage_spec.target_segment}
- 用户心理：{stage_spec.user_mindset}
- CTA 分层骨架：{' -> '.join(stage_spec.cta_framework)}

【目标渠道与原生载体规则】
{channel_rules_text}

【输出 JSON Schema 要求】
{{
  "strategy_rationale": "40-70字阐述为什么本阶段选择这样的叙事断点与载体组合",
  "cta_framework": [
    "步骤1...",
    "步骤2...",
    "步骤3...",
    "步骤4..."
  ],
  "channel_copies": [
    {{
      "channel_id": "必须与上面给定的 channel_id 完全一致",
      "channel_name": "渠道中文名",
      "title": "严格遵守该渠道标题字数上限的标题",
      "body": "该渠道正文（douyin 填 \"\"，其余渠道填各自原生正文）",
      "hashtags": ["#标签1", "#标签2"],
      "cta": "该渠道的明确行动号召",
      "extra_fields": {{
        "键名参考上面各渠道的 extra_fields": "对应值"
      }},
      "video_segments": [
        {{
          "panel_index": 1,
          "time_range": "0-10s",
          "camera_audio": "镜头缓慢推进 + 红烛燃烧环境音",
          "screen_text": "屏幕大花字（12字内）",
          "voiceover": "这一格的口播配音台词"
        }}
      ]
    }}
  ]
}}

严格检查项：
1. channel_copies 必须逐一覆盖上面列出的全部 {len(channel_specs)} 个 channel_id，不多不少。非 douyin 渠道 video_segments 留空数组 []。
{douyin_schema_rule}3. 如果是 sms，body 必须严格 <= 70 字（含【番茄小说】签名与回TD退订），title <= 16 字。
4. 如果是 app_push，title 必须 <= 18 字，body 必须 <= 30 字，宁短勿超。
5. 如果是 in_app_modal，title 必须 <= 14 字，extra_fields.button_text 必须 <= 8 字。
6. 如果是 xiaohongshu，title 必须 <= 22 字；如果是 wechat_oa，title 必须 <= 36 字且正文穿插分镜插图标记。
7. 正文写作必须自然像真人编辑或口播博主：直接从故事情境、人物动作或原话切入，严禁输出“前3秒：”“开场钩子：”“痛点：”“接着更绝的是”“换作别人早就”“鸡皮疙瘩起来了”等机械结构词或套话。
8. 若包含 wechat_group（私域社群），必须用真实书友在群里自发安利或随手吐槽的口吻（短句口语、有情绪共鸣、留白悬念、自然抛站队或猜测话题），严禁使用“各位书友注意”“点击下方小程序”“群主提醒”等客服公告腔。
9. 防剧透红线：所有渠道标题与正文均严禁剧透最终结局、真凶身份、关键底牌或反杀收尾，只展示情绪引爆点、冲突对峙与悬念断章。
10. 人群差异化要求：必须严格贴合【目标人群画像与表达规范】中的关注爽点与口吻称呼（如男性向严禁出现「姐妹」等女性向称呼，熟龄人群避免幼稚卖萌），触犯表达禁忌视为不合格。
11. 严禁出现“全网第一、史上最强、100%必看、稳赚不赔、绝对唯一、永久免费”等广告法高风险绝对化用词。
12. 所有正文对白与引用请统一使用中文弯引号“”或书名号《》，不要在 JSON 字符串值内部直接出现未转义的英文双引号 "。"""

    return system_prompt, user_prompt

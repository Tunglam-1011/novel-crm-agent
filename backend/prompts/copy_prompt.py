"""Prompt builder for Track B: CRM stage-specific multi-channel copy."""

from __future__ import annotations

import json
from typing import List

from backend.crm_rules import ChannelSpec, get_stage_spec, is_no_offer
from backend.schemas import GenerateCopyRequest


def build_copy_prompts(
    req: GenerateCopyRequest,
    channel_specs: List[ChannelSpec],
) -> tuple[str, str]:
    """Return (system_prompt, user_prompt) for Track B CRM copywriting."""
    stage_spec = get_stage_spec(req.crm_stage)
    hook_json = json.dumps(req.selected_hook.model_dump(), ensure_ascii=False)
    climaxes_json = json.dumps([c.model_dump() for c in req.selected_climaxes], ensure_ascii=False)

    if is_no_offer(req.offer_incentive):
        offer_rule = (
            "当前未配置任何活动福利。标题与正文中严禁编造或提及限免、限时免费、书币、赠币、"
            "半价、折扣、领券、优惠券、立减等未授权优惠承诺，仅依靠剧情悬念、人物张力与阅读入口推动点击。"
        )
    else:
        offer_rule = (
            f"本次活动配置的福利权益为：“{req.offer_incentive}”。"
            "请将该福利自然融入文案，严禁夸大或虚构除此之外的其他折扣与赠品。"
        )

    channel_rules_text = "\n".join(
        f"- channel_id=\"{ch.channel_id}\"（{ch.channel_name}）：{ch.description}。约束：{ch.writing_rules}；"
        f"建议 extra_fields 键：{', '.join(ch.extra_keys)}"
        for ch in channel_specs
    )

    system_prompt = (
        "你是小说平台资深 CRM 增长运营专家，精通公域拉新爆款推文、沉睡用户唤醒 Push/短信、"
        "以及站内付费追更转化话术。"
        "不同 CRM 阶段必须写出截然不同的语气、断点与字数密度，严禁换汤不换药。"
        "你必须严格输出一个合法 JSON 对象，禁止输出任何额外说明。"
    )

    user_prompt = f"""请基于已确认的小说钩子方案，针对【{stage_spec.stage_label}】这一 CRM 阶段，生成各目标渠道的高转化文案。

【项目信息】
- 书名：{req.novel_title}
- 识别题材 / 客群：{req.genre} / {req.target_audience}
- 核心矛盾：{req.core_conflict}
- 内容形态参考：{req.content_format}
- 福利权益设置：{req.offer_incentive}

【福利约束】
{offer_rule}

【CRM 阶段策略】
- 阶段名称：{stage_spec.stage_label}（{stage_spec.stage_id}）
- 触达人群：{stage_spec.target_segment}
- 用户心理：{stage_spec.user_mindset}
- CTA 分层骨架：{' -> '.join(stage_spec.cta_framework)}

【已确认钩子方案】
{hook_json}

【选中爽点】
{climaxes_json}

【目标渠道与刚性规则】
{channel_rules_text}

【输出 JSON Schema 要求】
{{
  "strategy_rationale": "80-120字阐述为什么本阶段选择这样的叙事断点、语气与福利钩子",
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
      "body": "严格遵守该渠道正文字数与文风要求的正文内容",
      "hashtags": ["#标签1", "#标签2"],
      "cta": "该渠道的明确行动号召",
      "extra_fields": {{
        "键名参考上面各渠道的 extra_fields": "对应值"
      }}
    }}
  ]
}}

严格检查项：
1. channel_copies 必须逐一覆盖上面列出的全部 {len(channel_specs)} 个 channel_id，不多不少。
2. 如果是 app_push，title 必须 <= 18 个汉字/字符，body 必须 <= 30 个汉字/字符，宁短勿超！
3. 如果是 in_app_modal，title 必须 <= 14 字，extra_fields.button_text 必须 <= 8 字。
4. 如果是 xiaohongshu，title 必须 <= 22 字。
5. 正文写作必须自然像真人编辑或口播博主：直接从故事情境、人物动作或原话切入，严禁在正文中输出“前3秒：”“开场钩子：”“痛点：”“接着更绝的是”“换作别人早就”“鸡皮疙瘩起来了”等机械结构词或套话。
6. 严禁出现“全网第一、史上最强、100%必看、稳赚不赔、绝对唯一、永久免费”等广告法高风险绝对化用词。"""

    return system_prompt, user_prompt

"""Prompt builder for Stage 1: novel understanding, climax ranking, and CRM hook planning."""

from __future__ import annotations

from backend.crm_rules import get_stage_spec, get_sub_scenario
from backend.schemas import NovelInputRequest


def build_analyze_prompts(req: NovelInputRequest) -> tuple[str, str]:
    """Return (system_prompt, user_prompt) for Stage 1 analysis."""
    stage_spec = get_stage_spec(req.crm_stage)
    sub_scenario = get_sub_scenario(req.crm_stage, req.crm_sub_scenario)

    system_prompt = (
        "你是资深网文平台 CRM 内容策划总监，擅长从中文网络小说中精准捕捉情绪爆点、核心冲突对峙与悬念断章，"
        "并针对不同生命周期客群设计高转化钩子。"
        "你严守防剧透原则，只输出吊足胃口的情绪与冲突张力，绝不提前泄露结局、真凶或底牌揭晓。"
        "你必须严格输出一个合法 JSON 对象，禁止输出任何 Markdown 代码块以外的解释文字。"
    )

    genre_line = (
        f"- 参考题材：{req.genre}"
        if req.genre
        else "- 题材类型：未预设，请根据正文自动识别贴切的题材标签（不限于常见网文分类）"
    )

    user_prompt = f"""请深度解析以下小说片段，先梳理人物情绪转折点（如隐忍蓄力、当众受辱、反杀前夜、惊愕窒息）与核心冲突升级线，再结合当前 CRM 触达阶段，自动识别题材与适配画风，提取候选爽点/悬念点（打分排序）与 2 到 3 套可由运营人员确认微调的切入方案。

【小说正文】
{req.novel_text}

【配置参数】
- 小说标题（若未指定请根据正文拟定吸睛书名）：{req.novel_title or "待模型拟定"}
{genre_line}
- 目标客群：{req.target_audience}
- 当前 CRM 触达阶段：{stage_spec.stage_label}（{stage_spec.stage_id}）
- 细分人群与触发场景：{sub_scenario.label}（触发时机：{sub_scenario.trigger}；用户状态：{sub_scenario.user_state}；选点侧重：{sub_scenario.strategy_hint}；核心指标：{sub_scenario.kpi}）
- 阶段目标人群特征：{stage_spec.target_segment} — {stage_spec.user_mindset}
- 本阶段选点准则：{stage_spec.hook_selection_rule}
- 计划分镜格数：{req.panel_count} 格（将直接用于分镜脚本与多平台原生载体适配）
- 活动福利设置：{req.offer_incentive}

【输出 JSON Schema 要求】
请严格按照以下键名输出合法 JSON：
{{
  "inferred_title": "字符串，小说书名或推广主标题（若输入已提供可沿用或润色）",
  "inferred_genre": "字符串，根据正文判断的简短题材标签（如：历史权谋、科幻悬疑、职场商战、校园成长等，限12字以内）",
  "suggested_visual_style": "字符串，从“全彩条漫 / 日系黑白 / Q版轻漫 / 厚涂插画”中推荐最契合正文氛围的一项",
  "chapter_summary": "字符串，60-100字概括该片段核心事件与节奏走向",
  "core_conflict": "字符串，一句话点破主角与反派/环境之间的核心矛盾",
  "characters": [
    {{
      "name": "人物姓名",
      "role": "主角 / 反派 / 关键配角",
      "traits": "性格标签与核心能力或伪装",
      "relationship": "与其他核心人物的关系张力"
    }}
  ],
  "climaxes": [
    {{
      "id": "climax_1",
      "title": "爽点短标题（10-18字）",
      "category": "信息差 / 打脸爽点 / 情绪峰值 / 悬念反转 四选一",
      "score": 95,
      "source_quote": "直接摘录原文中体现该爽点的1-2句关键原文",
      "reason": "25字以内概括该幕的情绪爆点、冲突张力或传播力",
      "recommended_for_stage": true
    }}
  ],
  "hook_plans": [
    {{
      "id": "hook_1",
      "name": "方案名称（如：开局信息差反杀流）",
      "angle": "切入视角（15字以内）",
      "opening_hook": "开场一句（用于第1格与文案开头，直接进入高情绪或强冲突场景，不写方法论标签）",
      "escalation": "中段情绪升级（推动矛盾激化、羞辱压迫或反杀蓄力，保持紧迫感）",
      "cliffhanger": "尾段停顿断点（停在反转前最后一秒或最窒息的悬念处，严禁剧透真相与结局）",
      "why_fit_crm": "30字以内说明这套角度为何契合当前【{stage_spec.stage_label}】人群心理",
      "selected_climax_ids": ["climax_1", "climax_2"]
    }}
  ]
}}

要求：
1. climaxes 按 score 从高到低输出 4 到 5 个候选（分数 60-99），优先抓取情绪拐点强、冲突尖锐、留有悬念的片段。
2. hook_plans 输出 2 到 3 个不同侧重点的方案，第一套设为最契合【{stage_spec.stage_label}】的首推方案。
3. 全局防剧透红线：climaxes 标题与理由、hook_plans 三段节奏只抛出诱因、矛盾对峙与反转前瞬间，严禁泄露最终结局、真凶身份、关键底牌揭晓结果或反杀收尾。
4. 所有内容必须忠实于输入的小说文本，禁止编造原文不存在的人物或剧情。"""

    return system_prompt, user_prompt

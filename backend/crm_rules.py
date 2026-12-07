"""Deterministic CRM stage rules, channel mapping, and copy compliance validators."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Literal

CRMStage = Literal["acquisition", "recall", "conversion"]

FORBIDDEN_AD_WORDS = (
    "全网第一",
    "史上最强",
    "100%必看",
    "稳赚不赔",
    "绝对唯一",
    "国家级",
    "永久免费",
)

UNAUTHORIZED_OFFER_WORDS = (
    "限免",
    "限时免费",
    "书币",
    "赠币",
    "半价",
    "折扣",
    "领券",
    "优惠券",
    "免费解锁",
    "免单",
    "立减",
)

VISUAL_STYLES = (
    "自动匹配",
    "全彩条漫",
    "日系黑白",
    "Q版轻漫",
    "厚涂插画",
)

OFFER_PRESETS = (
    {"id": "none", "label": "无福利"},
    {"id": "free_chapters", "label": "前几章限免"},
    {"id": "reading_coins", "label": "回归赠书币"},
    {"id": "first_unlock_discount", "label": "首章解锁优惠"},
)

NO_OFFER_VALUES = {"", "none", "无福利", "纯剧情无福利", "无"}


def is_no_offer(offer_incentive: str | None) -> bool:
    """Return True when no promotional perk is configured."""
    return (offer_incentive or "").strip() in NO_OFFER_VALUES


@dataclass(frozen=True)
class ChannelSpec:
    """Rules and metadata for a single CRM distribution channel."""

    channel_id: str
    channel_name: str
    stage: CRMStage
    description: str
    title_max_chars: int | None
    body_min_chars: int | None
    body_max_chars: int | None
    extra_keys: tuple[str, ...]
    writing_rules: str


@dataclass(frozen=True)
class CRMStageSpec:
    """Lifecycle definition driving hook selection, storyboard pauses, and copy strategy."""

    stage_id: CRMStage
    stage_label: str
    target_segment: str
    user_mindset: str
    hook_selection_rule: str
    comic_breakpoint_rule: str
    cta_framework: tuple[str, ...]
    default_channels: tuple[str, ...]


CHANNEL_SPECS: Dict[str, ChannelSpec] = {
    "douyin": ChannelSpec(
        channel_id="douyin",
        channel_name="抖音",
        stage="acquisition",
        description="短视频口播或漫画解说，开场直接进剧情冲突并引导搜书",
        title_max_chars=45,
        body_min_chars=80,
        body_max_chars=260,
        extra_keys=("estimated_duration", "opening_3s_hook"),
        writing_rules="发布标题不超过45字；口播稿约120-230字，第一句直接抛场景或人物台词（严禁出现“前3秒：”“开场钩子：”等结构标签词），用自然口语短句讲完反转，结尾引导站内搜书。",
    ),
    "xiaohongshu": ChannelSpec(
        channel_id="xiaohongshu",
        channel_name="小红书",
        stage="acquisition",
        description="图文种草笔记，像真实读者分享书评与情绪点",
        title_max_chars=22,
        body_min_chars=100,
        body_max_chars=320,
        extra_keys=("cover_line", "interaction_question"),
        writing_rules="笔记标题不超过22字；正文用自然分享语气聊剧情反差和看点，避免“姐妹们快看”“鸡皮疙瘩”等套话堆砌，结尾留一个自然讨论问题。",
    ),
    "weibo": ChannelSpec(
        channel_id="weibo",
        channel_name="微博 / 公众号",
        stage="acquisition",
        description="短评快推与长图文导流，用原著细节和对话引流",
        title_max_chars=36,
        body_min_chars=70,
        body_max_chars=260,
        extra_keys=("topic_tag", "highlight_quote"),
        writing_rules="导语标题点出剧情反差；正文结合原著细节或对峙台词简述看点并附带话题标签，引导试读第一章，口吻克制自然。",
    ),
    "app_push": ChannelSpec(
        channel_id="app_push",
        channel_name="App Push",
        stage="recall",
        description="沉睡读者手机通知栏唤醒，严格控字数、高紧迫感悬念",
        title_max_chars=18,
        body_min_chars=12,
        body_max_chars=30,
        extra_keys=("deep_link_tip", "send_timing"),
        writing_rules="标题严格不超过18字，正文严格不超过30字！禁止空泛问候；若有配置福利则结合所选福利，若无福利则仅靠未完剧情悬念唤回，严禁编造优惠。",
    ),
    "sms_community": ChannelSpec(
        channel_id="sms_community",
        channel_name="短信 / 私域社群",
        stage="recall",
        description="沉睡用户短信与读者社群触达，回顾剧情断点引导回流",
        title_max_chars=24,
        body_min_chars=40,
        body_max_chars=110,
        extra_keys=("benefit_hook", "compliance_suffix"),
        writing_rules="正文控制在60-95字，包含{用户昵称}称呼占位与上次读到的情绪断点回顾；若有配置福利则准确写入，若无福利则不写任何赠币限免，短信类提示退订规范占位。",
    ),
    "in_app_modal": ChannelSpec(
        channel_id="in_app_modal",
        channel_name="站内弹窗",
        stage="conversion",
        description="追更卡点强转化弹窗，推动解锁后续章节或加入书架",
        title_max_chars=14,
        body_min_chars=20,
        body_max_chars=55,
        extra_keys=("button_text", "secondary_button"),
        writing_rules="弹窗主标题不超过14字；副文案25-45字直击当前悬念何时揭晓，有配置福利时结合所选福利，无福利时禁止编造折扣；主按钮不超过8字（如“立即解锁下章”）。",
    ),
    "chapter_end_guide": ChannelSpec(
        channel_id="chapter_end_guide",
        channel_name="章末引导话术",
        stage="conversion",
        description="免费章尾部嵌入式追更卡，用作者/系统口吻承接情绪并导流下一章",
        title_max_chars=20,
        body_min_chars=35,
        body_max_chars=120,
        extra_keys=("next_chapter_preview", "action_prompt"),
        writing_rules="承接最后一幕的悬念提问，剧透半句下一章反转方向但不剧透结果，自然引导点击“加书架追更”或“继续阅读下一章”。",
    ),
}

CRM_STAGES: Dict[CRMStage, CRMStageSpec] = {
    "acquisition": CRMStageSpec(
        stage_id="acquisition",
        stage_label="公域拉新",
        target_segment="尚未接触本书的泛题材潜在新客",
        user_mindset="刷信息流停留时间短，对陌生书名缺乏耐心，只对反差人设和立得住的冲突停下脚步",
        hook_selection_rule="挑开篇信息差明显、人物处境反差大、一两句话就能看懂敌我冲突的片段",
        comic_breakpoint_rule="最后1格停在旧冲突刚占上风、新人物或新变量突然现身的悬念画面",
        cta_framework=(
            "开篇第一句抛入具体场景或反差处境",
            "中段用短句对话或动作推进冲突",
            "尾段停在即将揭晓的关键转折前",
            "结尾给出完整书名与免费试读入口",
        ),
        default_channels=("douyin", "xiaohongshu", "weibo"),
    ),
    "recall": CRMStageSpec(
        stage_id="recall",
        stage_label="沉睡召回",
        target_segment="曾阅读或加书架但近7-30天未回访的流失/沉睡用户",
        user_mindset="对故事已有基础认知但中断阅读，需要“替主角意难平的未完结局”加上低门槛福利唤回",
        hook_selection_rule="优先挑选主角反击蓄力、反派露出马脚或剧情即将反转的“半截高潮点”，唤起追看惯性",
        comic_breakpoint_rule="分镜重在还原“剑拔弩张的对峙瞬间”，停在主角即将摊牌或底牌刚亮出一半的画面",
        cta_framework=(
            "1句话唤醒人物关系与当时卡点",
            "点明反击即将开始制造好奇缺口",
            "叠加限免章节或赠币降低回流门槛",
            "给出直达断更处的单步点击动作",
        ),
        default_channels=("app_push", "sms_community"),
    ),
    "conversion": CRMStageSpec(
        stage_id="conversion",
        stage_label="追更转化",
        target_segment="正在连读免费章节尾部的高意向活跃读者",
        user_mindset="已经入戏并关心人物命运，愿意为“立刻知道下一秒结局”付出追更或付费动作",
        hook_selection_rule="优先挑选情绪峰值最高、伏笔即将兑现且留下不可预测后果的卡点片段",
        comic_breakpoint_rule="分镜聚焦特写情绪爆发与关键信物/人物现身，尾格定格在命运转折前最后1秒",
        cta_framework=(
            "紧扣当前页面刚发生的情绪峰值",
            "暗示下一章立刻揭晓关键真相或爽感兑现",
            "提供加书架提醒或首章解锁优惠减少犹豫",
            "用极短动词按钮完成临门一脚转化",
        ),
        default_channels=("in_app_modal", "chapter_end_guide"),
    ),
}


def get_stage_spec(stage: CRMStage) -> CRMStageSpec:
    """Return CRM stage specification."""
    return CRM_STAGES[stage]


def resolve_channels(stage: CRMStage, requested_channels: List[str] | None) -> List[ChannelSpec]:
    """Validate requested channel IDs or fall back to stage defaults."""
    stage_spec = get_stage_spec(stage)
    if not requested_channels:
        return [CHANNEL_SPECS[cid] for cid in stage_spec.default_channels]

    resolved: List[ChannelSpec] = []
    seen = set()
    for cid in requested_channels:
        if cid in CHANNEL_SPECS and cid not in seen:
            resolved.append(CHANNEL_SPECS[cid])
            seen.add(cid)
    if not resolved:
        return [CHANNEL_SPECS[cid] for cid in stage_spec.default_channels]
    return resolved


def validate_channel_copy(
    channel_id: str,
    title: str,
    body: str,
    extra_fields: Dict[str, str],
    offer_incentive: str | None = None,
) -> tuple[bool, Dict[str, int], List[str]]:
    """Run deterministic character-limit, ad-law, and offer-guardrail checks on generated copy."""
    spec = CHANNEL_SPECS.get(channel_id)
    title_len = len((title or "").strip())
    body_len = len((body or "").strip())
    char_counts = {"title_chars": title_len, "body_chars": body_len}
    warnings: List[str] = []

    if spec:
        if spec.title_max_chars is not None and title_len > spec.title_max_chars:
            warnings.append(
                f"标题共 {title_len} 字，超出 {spec.channel_name} 建议上限 {spec.title_max_chars} 字"
            )
        if spec.body_max_chars is not None and body_len > spec.body_max_chars:
            warnings.append(
                f"正文共 {body_len} 字，超出 {spec.channel_name} 建议上限 {spec.body_max_chars} 字"
            )
        if spec.body_min_chars is not None and body_len < spec.body_min_chars:
            warnings.append(
                f"正文共 {body_len} 字，低于 {spec.channel_name} 建议下限 {spec.body_min_chars} 字"
            )

    if channel_id == "in_app_modal":
        btn = (extra_fields.get("button_text") or "").strip()
        char_counts["button_chars"] = len(btn)
        if len(btn) > 8:
            warnings.append(f"主按钮文案共 {len(btn)} 字，建议不超过 8 字")

    combined = " ".join([title or "", body or "", *extra_fields.values()])
    for bad in FORBIDDEN_AD_WORDS:
        if bad in combined:
            warnings.append(f"包含广告法高风险绝对化用词：{bad}")

    if offer_incentive is not None and is_no_offer(offer_incentive):
        primary_text = f"{title or ''} {body or ''}"
        leaked = [w for w in UNAUTHORIZED_OFFER_WORDS if w in primary_text]
        if leaked:
            warnings.append(f"未配置福利，包含优惠词：{'、'.join(leaked)}")

    return (len(warnings) == 0, char_counts, warnings)

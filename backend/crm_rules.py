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
    format_label: str
    media_type: str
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


@dataclass(frozen=True)
class CRMSubScenario:
    """Fine-grained CRM trigger scenario and audience state within a stage."""

    scenario_id: str
    stage: CRMStage
    label: str
    trigger: str
    user_state: str
    strategy_hint: str
    kpi: str


@dataclass(frozen=True)
class AudienceProfile:
    """Demographic & psychographic copywriting profile for target audience."""

    audience_id: str
    label: str
    focus: str
    tone: str
    avoid: str


CHANNEL_SPECS: Dict[str, ChannelSpec] = {
    "douyin": ChannelSpec(
        channel_id="douyin",
        channel_name="抖音",
        stage="acquisition",
        format_label="漫剧短视频",
        media_type="video",
        description="漫剧解说短视频，分镜时间轴联动配音口播、花字与评论区搜书口令",
        title_max_chars=45,
        body_min_chars=80,
        body_max_chars=260,
        extra_keys=("bgm_style", "pinned_comment", "search_keyword"),
        writing_rules="发布标题不超过45字；必须输出与分镜格数逐一对应的 video_segments（含时段 time_range、运镜音效 camera_audio、屏幕花字 screen_text、配音口播 voiceover），同时将完整口播串联写入 body（80-260字，严禁出现“前3秒：”“开场钩子：”等结构标签词），并在 extra_fields 提供 BGM 建议和置顶搜书口令。",
    ),
    "xiaohongshu": ChannelSpec(
        channel_id="xiaohongshu",
        channel_name="小红书",
        stage="acquisition",
        format_label="滑动图文笔记",
        media_type="carousel",
        description="滑动图文种草笔记，首图封面大字配滑屏分镜与真实读者口吻分享",
        title_max_chars=22,
        body_min_chars=100,
        body_max_chars=320,
        extra_keys=("cover_line", "slide_plan", "interaction_question"),
        writing_rules="笔记标题不超过22字；正文用自然分享语气聊剧情反差和看点，避免“姐妹们快看”“鸡皮疙瘩”等套话堆砌；extra_fields 包含封面大字 cover_line、滑动配图节奏 slide_plan 和评论区互动问题 interaction_question。",
    ),
    "wechat_oa": ChannelSpec(
        channel_id="wechat_oa",
        channel_name="微信公众号",
        stage="acquisition",
        format_label="条漫长图文",
        media_type="article",
        description="条漫长图文推送，穿插分镜插图与原著关键对白，文末留悬念导流阅读原文",
        title_max_chars=36,
        body_min_chars=120,
        body_max_chars=420,
        extra_keys=("digest", "read_more_cta", "highlight_quote"),
        writing_rules="文章标题不超过36字；正文（120-420字）需自然穿插“[插入分镜 1-2]”“[插入分镜 3-4]”排版标记并保留原著细节或对白，卡在关键反转前引导点击“阅读原文”；extra_fields 包含摘要 digest、阅读原文话术 read_more_cta 与金句 highlight_quote。",
    ),
    "app_push": ChannelSpec(
        channel_id="app_push",
        channel_name="App Push",
        stage="recall",
        format_label="锁屏短推",
        media_type="push",
        description="沉睡读者手机通知栏唤醒，严格控字数、高紧迫感悬念",
        title_max_chars=18,
        body_min_chars=12,
        body_max_chars=30,
        extra_keys=("deep_link_tip", "send_timing"),
        writing_rules="标题严格不超过18字，正文严格不超过30字！禁止空泛问候；若有配置福利则结合所选福利，若无福利则仅靠未完剧情悬念唤回，严禁编造优惠。",
    ),
    "sms": ChannelSpec(
        channel_id="sms",
        channel_name="短信通知",
        stage="recall",
        format_label="70字纯文本短信",
        media_type="sms",
        description="运营商单条计费纯文本短信召回，严格控制在70字以内含签名与退订尾缀",
        title_max_chars=16,
        body_min_chars=30,
        body_max_chars=70,
        extra_keys=("sms_signature", "compliance_suffix"),
        writing_rules="正文严格不超过70字（含【番茄小说】签名、{用户昵称}、剧情断点回顾、短链占位和回TD退订尾缀）；title 写简短任务主题（<=16字）；有福利才写福利，无福利严禁编造赠币限免。",
    ),
    "wechat_group": ChannelSpec(
        channel_id="wechat_group",
        channel_name="私域社群",
        stage="recall",
        format_label="微信群配图卡",
        media_type="community",
        description="读者微信群内熟人书友口吻安利，配合单格高能漫画图与小程序直达卡",
        title_max_chars=24,
        body_min_chars=40,
        body_max_chars=140,
        extra_keys=("attach_panel_tip", "group_prompt", "miniapp_desc"),
        writing_rules="title 作为小程序卡片标题（<=24字）；body 用群里刚刷完更新的真实书友口吻（40-140字），带情绪共鸣和悬念留白（绝不剧透结局或反转真相），自然带出讨论，严禁使用“各位书友注意”“点击下方小程序”等公告腔；extra_fields 给出建议附图 attach_panel_tip、群内接龙站队提问 group_prompt 与小程序摘要 miniapp_desc。",
    ),
    "in_app_modal": ChannelSpec(
        channel_id="in_app_modal",
        channel_name="站内弹窗",
        stage="conversion",
        format_label="强转化弹窗",
        media_type="modal",
        description="追更卡点强转化弹窗，推动解锁后续章节或加入书架",
        title_max_chars=14,
        body_min_chars=20,
        body_max_chars=55,
        extra_keys=("button_text", "secondary_button"),
        writing_rules="弹窗主标题不超过14字；副文案25-45字直击当前悬念何时揭晓，有配置福利时结合所选福利，无福利时禁止编造折扣；主按钮不超过8字（如“立即解锁下章”）。",
    ),
    "chapter_end_guide": ChannelSpec(
        channel_id="chapter_end_guide",
        channel_name="章末引导",
        stage="conversion",
        format_label="嵌入式追更卡",
        media_type="card",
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
        default_channels=("douyin", "xiaohongshu", "wechat_oa"),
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
        default_channels=("app_push", "sms", "wechat_group"),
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


def estimate_video_duration(panel_count: int) -> str:
    """Estimate natural comic-drama video duration from storyboard panel count."""
    if panel_count <= 3:
        return "约 30 秒"
    if panel_count == 4:
        return "约 45 秒"
    return "约 60 秒"


def get_stage_spec(stage: CRMStage) -> CRMStageSpec:
    """Return CRM stage specification."""
    return CRM_STAGES[stage]


CRM_SUB_SCENARIOS: Dict[str, CRMSubScenario] = {
    "cold_feed": CRMSubScenario(
        scenario_id="cold_feed",
        stage="acquisition",
        label="冷启动泛流量",
        trigger="公域信息流随机刷到",
        user_state="无预设期待，前两秒决定滑走还是停留",
        strategy_hint="弱化复杂背景铺垫，首句直接抛最极端的冲突画面或反常识动作",
        kpi="点击进端率 / 3秒完播",
    ),
    "genre_interest": CRMSubScenario(
        scenario_id="genre_interest",
        stage="acquisition",
        label="同题材兴趣潜客",
        trigger="近期搜过或看过同类题材",
        user_state="偏好明确但对千篇一律的套路审美疲劳",
        strategy_hint="突出本文区别于同类老套路的反杀细节、人设反差或信息差爽点",
        kpi="搜书进章率",
    ),
    "hot_rank_spill": CRMSubScenario(
        scenario_id="hot_rank_spill",
        stage="acquisition",
        label="爆款榜单借势",
        trigger="热门榜/话题飙升期外部扩散",
        user_state="被热议口碑吸引，想快速验证值不值得追",
        strategy_hint="用一句话点清整段最出圈名场面，顺带给出试读直达路径",
        kpi="加书架留存率",
    ),
    "light_dormant": CRMSubScenario(
        scenario_id="light_dormant",
        stage="recall",
        label="轻度断更 3-7天",
        trigger="连续 3 到 7 天未打开本书",
        user_state="还记得主角与核心矛盾，但上次停在平缓过渡章",
        strategy_hint="不啰嗦前情，直接抛出一句最新未完悬念或反派挑衅台词唤回",
        kpi="次日回流点击率",
    ),
    "deep_dormant": CRMSubScenario(
        scenario_id="deep_dormant",
        stage="recall",
        label="深度流失 15天+",
        trigger="超过 15 天未登录或弃书已久",
        user_state="已模糊前期人设与恩怨线，仅靠单句台词缺乏代入感",
        strategy_hint="先用十余字精炼唤起核心冲突记忆，再接大反转与福利/强钩子拉回",
        kpi="30日沉默激活率",
    ),
    "chapter_update": CRMSubScenario(
        scenario_id="chapter_update",
        stage="recall",
        label="大章高潮更新",
        trigger="收藏书籍迎来关键反杀/揭秘大章",
        user_state="曾加入书架等养肥，等待核心爽点集中兑现",
        strategy_hint="强调“伏笔揭晓 / 正面算账”节点已到，引导直达最新高潮章",
        kpi="直达末章阅读率",
    ),
    "trial_to_shelf": CRMSubScenario(
        scenario_id="trial_to_shelf",
        stage="conversion",
        label="试读未加书架",
        trigger="读完试读开篇准备退出",
        user_state="对剧情有点兴趣但尚未建立追更习惯",
        strategy_hint="卡在最焦灼悬念瞬间拦截，强化加书架追后续的低门槛动作",
        kpi="加书架转化率",
    ),
    "mid_book_engage": CRMSubScenario(
        scenario_id="mid_book_engage",
        stage="conversion",
        label="连载追更促活",
        trigger="章末短暂停留或出现付费/解锁犹豫",
        user_state="已投入阅读成本，需要明确下一章爽点预期推动连读",
        strategy_hint="承接上一秒对话给出下章具体对抗预告，用短动词完成顺滑连读",
        kpi="下一章续读率",
    ),
}


def list_sub_scenarios_for_stage(stage: CRMStage) -> List[CRMSubScenario]:
    """Return ordered sub-scenarios belonging to the given CRM stage."""
    return [sub for sub in CRM_SUB_SCENARIOS.values() if sub.stage == stage]


def get_sub_scenario(stage: CRMStage, scenario_id: str | None) -> CRMSubScenario:
    """Resolve requested sub-scenario matching stage, falling back to first stage scenario."""
    if scenario_id and scenario_id in CRM_SUB_SCENARIOS:
        matched = CRM_SUB_SCENARIOS[scenario_id]
        if matched.stage == stage:
            return matched
    candidates = list_sub_scenarios_for_stage(stage)
    return candidates[0]


AUDIENCE_PROFILES: Dict[str, AudienceProfile] = {
    "18-30 女性": AudienceProfile(
        audience_id="18-30 女性",
        label="18-30 女性",
        focus="强情绪代入、人物关系张力、当众打脸与反差爽感",
        tone="自然有网感的口语表达，社群可用「姐妹们」「谁懂啊」等真实追书口吻",
        avoid="严禁生硬说教、官话套话或油腻男性向称呼",
    ),
    "25-40 女性": AudienceProfile(
        audience_id="25-40 女性",
        label="25-40 女性",
        focus="主角智商在线、清醒反击、现实困境破局与利落节奏",
        tone="克制干练、有生活洞察与情绪分寸，句式利落少堆砌感叹号",
        avoid="严禁幼稚卖萌、过度悬浮喊口号或油腻说教",
    ),
    "18-30 男性": AudienceProfile(
        audience_id="18-30 男性",
        label="18-30 男性",
        focus="快节奏、硬核信息差、直球压制与痛快反杀底牌",
        tone="干脆直接、带爽感与节奏冲击，社群可用「兄弟们」「老铁」等自然口吻",
        avoid="严禁出现「姐妹们」「闺蜜」等女性向称呼或拖沓抒情",
    ),
    "25-40 男性": AudienceProfile(
        audience_id="25-40 男性",
        label="25-40 男性",
        focus="格局博弈、现实利益纠葛、细节伏笔与隐忍后的精准反制",
        tone="沉稳老练、有现实质感与压迫感，短句克制",
        avoid="严禁中二喊口号、幼稚网络烂梗以及女性向称呼",
    ),
}


def get_audience_profile(audience: str | None) -> AudienceProfile:
    """Return matching audience profile, falling back to 18-30 女性."""
    key = (audience or "").strip()
    if key in AUDIENCE_PROFILES:
        return AUDIENCE_PROFILES[key]
    return AUDIENCE_PROFILES["18-30 女性"]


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
    extra_texts: List[str] | None = None,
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

    extra_pool = " ".join(extra_texts or [])
    combined = " ".join([title or "", body or "", *extra_fields.values(), extra_pool])
    for bad in FORBIDDEN_AD_WORDS:
        if bad in combined:
            warnings.append(f"包含广告法高风险绝对化用词：{bad}")

    if offer_incentive is not None and is_no_offer(offer_incentive):
        primary_text = f"{title or ''} {body or ''} {extra_pool}"
        leaked = [w for w in UNAUTHORIZED_OFFER_WORDS if w in primary_text]
        if leaked:
            warnings.append(f"未配置福利，包含优惠词：{'、'.join(leaked)}")

    return (len(warnings) == 0, char_counts, warnings)

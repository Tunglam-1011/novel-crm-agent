"""Unit tests for CRM rules, channel mapping, and copy compliance checks."""

from pydantic import ValidationError
import pytest

from backend.crm_rules import get_sub_scenario, resolve_channels, validate_channel_copy
from backend.prompts.analyze_prompt import build_analyze_prompts
from backend.schemas import NovelInputRequest


def test_resolve_channels_defaults_per_stage():
    acq = [c.channel_id for c in resolve_channels("acquisition", None)]
    rec = [c.channel_id for c in resolve_channels("recall", None)]
    conv = [c.channel_id for c in resolve_channels("conversion", None)]

    assert acq == ["douyin", "xiaohongshu", "wechat_oa"]
    assert rec == ["app_push", "sms", "wechat_group"]
    assert conv == ["in_app_modal", "chapter_end_guide"]


def test_resolve_channels_deduplicates_and_filters_unknown():
    resolved = resolve_channels("recall", ["app_push", "unknown_x", "app_push"])
    assert [c.channel_id for c in resolved] == ["app_push"]


def test_sub_scenario_resolution_and_prompt_injection():
    deep = get_sub_scenario("recall", "deep_dormant")
    assert deep.label == "深度流失 15天+"
    assert get_sub_scenario("conversion", "deep_dormant").stage == "conversion"

    req = NovelInputRequest(
        novel_text="测试文本。" * 20,
        crm_stage="recall",
        crm_sub_scenario="deep_dormant",
        panel_count=4,
    )
    _, usr = build_analyze_prompts(req)
    assert "深度流失 15天+" in usr
    assert deep.kpi in usr


def test_validate_app_push_limits_and_forbidden_words():
    ok_passed, ok_counts, ok_warnings = validate_channel_copy(
        "app_push",
        title="门外那位刚开口了",
        body="限免券已到账，快看反杀结局",
        extra_fields={"deep_link_tip": "第2章"},
    )
    assert ok_passed is True
    assert ok_warnings == []
    assert ok_counts["title_chars"] <= 18
    assert ok_counts["body_chars"] <= 30

    bad_passed, _, bad_warnings = validate_channel_copy(
        "app_push",
        title="这是一条故意超过十八个字的超级长手机推送标题",
        body="全网第一必看！这本小说简直太好看了，赶快点击进来免费看完整内容吧不要错过！",
        extra_fields={},
    )
    assert bad_passed is False
    assert any("标题共" in w for w in bad_warnings)
    assert any("正文共" in w for w in bad_warnings)
    assert any("全网第一" in w for w in bad_warnings)


def test_validate_in_app_modal_button_limit():
    passed, counts, warnings = validate_channel_copy(
        "in_app_modal",
        title="下一秒当场反杀",
        body="新人物已推门入场，真相就在下章揭晓。现在解锁享首章半价！",
        extra_fields={"button_text": "立即点击这里解锁全部章节"},
    )
    assert passed is False
    assert counts["button_chars"] > 8
    assert any("主按钮文案" in w for w in warnings)


def test_novel_input_request_validation():
    with pytest.raises(ValidationError):
        NovelInputRequest(novel_text="太短了")

    with pytest.raises(ValidationError):
        NovelInputRequest(novel_text="字" * 80, panel_count=10)


def test_validate_no_offer_guardrail():
    blocked, _, warnings = validate_channel_copy(
        "app_push",
        title="门外那位已开口",
        body="限免券已到账，快来看后续",
        extra_fields={},
        offer_incentive="无福利",
    )
    assert blocked is False
    assert any("未配置福利" in w and "限免" in w for w in warnings)

    allowed, _, ok_warnings = validate_channel_copy(
        "app_push",
        title="门外那位已开口",
        body="限免券已到账，快来看后续",
        extra_fields={},
        offer_incentive="前几章限免",
    )
    assert allowed is True
    assert ok_warnings == []


def test_validate_sms_length_and_extra_texts_guardrail():
    too_long = "【番茄小说】{用户昵称}，这是故意拉长超过七十个汉字上限的一段测试短信通知，用来触发平台字数限制校验提醒，请核对字数统计是否已经稳稳超过七十个字符的限制阈值。回TD退订"
    sms_ok, sms_counts, sms_warns = validate_channel_copy(
        "sms",
        title="断更召回",
        body=too_long,
        extra_fields={},
    )
    assert sms_ok is False
    assert sms_counts["body_chars"] > 70
    assert any("超出 短信通知" in w for w in sms_warns)

    seg_blocked, _, seg_warns = validate_channel_copy(
        "douyin",
        title="404号病例",
        body="正常旁白正文",
        extra_fields={},
        offer_incentive="无福利",
        extra_texts=["今天领券限免免费看全本"],
    )
    assert seg_blocked is False
    assert any("未配置福利" in w for w in seg_warns)


def test_audience_profile_injection_and_mock_differentiation():
    from backend.crm_rules import AUDIENCE_PROFILES, get_audience_profile, resolve_channels
    from backend.prompts.copy_prompt import build_copy_prompts
    from backend.sample_data import SAMPLE_NOVELS, build_mock_analysis, build_mock_copy
    from backend.schemas import GenerateCopyRequest, NovelInputRequest

    assert len(AUDIENCE_PROFILES) == 4
    male_young = get_audience_profile("18-30 男性")
    assert "兄弟" in male_young.tone
    assert "姐妹" in male_young.avoid

    sample = SAMPLE_NOVELS[0]
    analysis = build_mock_analysis(
        NovelInputRequest(
            novel_text=sample["text"],
            novel_title=sample["title"],
            crm_stage="recall",
            panel_count=4,
            offer_incentive="无福利",
        )
    )
    channels = resolve_channels("recall", ["wechat_group", "app_push"])
    req_male = GenerateCopyRequest(
        novel_text=sample["text"],
        novel_title=analysis.inferred_title,
        genre=analysis.inferred_genre,
        target_audience="18-30 男性",
        crm_stage="recall",
        crm_sub_scenario="light_dormant",
        channels=["wechat_group", "app_push"],
        panel_count=4,
        core_conflict=analysis.core_conflict,
        selected_hook=analysis.hook_plans[0],
        selected_climaxes=analysis.climaxes[:2],
        offer_incentive="无福利",
    )
    _, copy_prompt = build_copy_prompts(req_male, channels)
    assert "18-30 男性" in copy_prompt
    assert male_young.avoid in copy_prompt

    res_male = build_mock_copy(req_male)
    req_female = req_male.model_copy(update={"target_audience": "18-30 女性"})
    res_female = build_mock_copy(req_female)

    male_group = next(c for c in res_male.channel_copies if c.channel_id == "wechat_group")
    female_group = next(c for c in res_female.channel_copies if c.channel_id == "wechat_group")
    assert "兄弟" in male_group.body
    assert "姐妹" in female_group.body
    assert "姐妹" not in male_group.body
    assert male_group.compliance.passed is True
    assert female_group.compliance.passed is True

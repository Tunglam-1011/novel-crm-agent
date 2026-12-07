"""Unit tests for CRM rules, channel mapping, and copy compliance checks."""

from pydantic import ValidationError
import pytest

from backend.crm_rules import resolve_channels, validate_channel_copy
from backend.schemas import NovelInputRequest


def test_resolve_channels_defaults_per_stage():
    acq = [c.channel_id for c in resolve_channels("acquisition", None)]
    rec = [c.channel_id for c in resolve_channels("recall", None)]
    conv = [c.channel_id for c in resolve_channels("conversion", None)]

    assert acq == ["douyin", "xiaohongshu", "weibo"]
    assert rec == ["app_push", "sms_community"]
    assert conv == ["in_app_modal", "chapter_end_guide"]


def test_resolve_channels_deduplicates_and_filters_unknown():
    resolved = resolve_channels("recall", ["app_push", "unknown_x", "app_push"])
    assert [c.channel_id for c in resolved] == ["app_push"]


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

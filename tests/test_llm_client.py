"""Unit tests for JSON extraction, structured validation, fallback, and repair retries."""

import asyncio
from types import SimpleNamespace
import httpx
from openai import APIStatusError, BadRequestError
import pytest

from backend.config import ImageSettings, LLMSettings
from backend import llm_client
from backend.crm_rules import resolve_channels
from backend.llm_client import LLMClientError, MissingAPIKeyError, extract_json_text, generate_structured
from backend.prompts.analyze_prompt import build_analyze_prompts
from backend.prompts.comic_prompt import build_comic_prompts, build_single_panel_prompts
from backend.prompts.copy_prompt import build_copy_prompts
from backend.schemas import (
    CharacterProfile,
    CharacterVisualLock,
    ClimaxCandidate,
    GenerateComicRequest,
    GenerateCopyRequest,
    HookPlan,
    NovelInputRequest,
    PanelLLMOutput,
    Phase2ImageSlot,
    StoryboardPanel,
)


class _FakeCompletions:
    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = []

    async def create(self, **kwargs):
        self.calls.append(kwargs)
        next_item = self._responses.pop(0)
        if isinstance(next_item, Exception):
            raise next_item
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=next_item))]
        )


def _fake_factory(completions):
    def _build(_settings):
        return SimpleNamespace(chat=SimpleNamespace(completions=completions))

    return _build


def test_extract_json_strips_think_and_markdown_fences():
    raw = (
        "<think>先分析一下 JSON 结构 {ignore: this}</think>\n"
        "```json\n"
        '{"panel_index": 1, "title": "测试{标题}", "hook_role": "开场", '
        '"shot_type": "中景", "emotion": "冷冽", "action_description": "推门而入", '
        '"dialogue_caption": "他说：\\"来了\\"", "image_prompt": "q版, 无文字"}\n'
        "```\n说明文字。"
    )
    extracted = extract_json_text(raw)
    assert extracted.startswith("{")
    assert extracted.endswith("}")
    assert '"panel_index": 1' in extracted


def test_generate_structured_missing_key_raises():
    settings = LLMSettings(
        base_url="https://api.deepseek.com/v1",
        api_key="your_api_key_here",
        model="deepseek-chat",
        temperature=0.6,
        timeout_seconds=30.0,
    )
    with pytest.raises(MissingAPIKeyError):
        asyncio.run(generate_structured("sys", "usr", PanelLLMOutput, settings))


def test_generate_structured_fallback_and_repair_retry():
    settings = LLMSettings(
        base_url="https://api.deepseek.com/v1",
        api_key="sk-test-123",
        model="deepseek-chat",
        temperature=0.6,
        timeout_seconds=30.0,
    )
    req = httpx.Request("POST", "https://api.deepseek.com/v1/chat/completions")
    resp = httpx.Response(400, request=req)
    bad_req_err = BadRequestError("response_format json_object is unsupported", response=resp, body=None)

    invalid_json_first = '{"panel_index": 1, "title": "缺字段"}'
    valid_json_second = (
        '{"panel_index": 1, "title": "红烛惊醒", "hook_role": "开场信息差", '
        '"shot_type": "中景", "emotion": "冷冽", "action_description": "睁眼看穿茶汤", '
        '"dialogue_caption": "这一世我绝不喝这杯茶", "image_prompt": "chibi ancient, no text"}'
    )
    completions = _FakeCompletions([bad_req_err, invalid_json_first, valid_json_second])

    result = asyncio.run(
        generate_structured(
            "sys",
            "usr",
            PanelLLMOutput,
            settings,
            client_factory=_fake_factory(completions),
        )
    )

    assert result.panel_index == 1
    assert result.title == "红烛惊醒"
    # Call 1 failed on response_format, Call 2 fell back without response_format, Call 3 repaired JSON
    assert len(completions.calls) == 3
    assert "response_format" in completions.calls[0]
    assert "response_format" not in completions.calls[1]


def test_image_connection_retrieve_and_404_fallback():
    missing = ImageSettings(
        base_url="https://api.openai.com/v1",
        api_key="your_image_api_key_here",
        model="gpt-image-1",
        size="1024x1024",
        quality="medium",
        timeout_seconds=30.0,
    )
    with pytest.raises(MissingAPIKeyError):
        asyncio.run(llm_client.test_image_connection(missing))

    active = ImageSettings(
        base_url="https://api.openai.com/v1",
        api_key="sk-img-test",
        model="gpt-image-1",
        size="1024x1536",
        quality="high",
        timeout_seconds=30.0,
    )

    class _OkModels:
        async def retrieve(self, model_name):
            return SimpleNamespace(id=model_name)

        async def list(self):
            return SimpleNamespace(data=[])

    reply_ok = asyncio.run(
        llm_client.test_image_connection(active, client_factory=lambda _s: SimpleNamespace(models=_OkModels()))
    )
    assert "gpt-image-1" in reply_ok
    assert "1024x1536" in reply_ok

    req = httpx.Request("GET", "https://api.openai.com/v1/models/gpt-image-1")
    resp = httpx.Response(404, request=req)
    not_found = APIStatusError("not found", response=resp, body=None)

    class _FallbackModels:
        def __init__(self):
            self.list_called = False

        async def retrieve(self, _model_name):
            raise not_found

        async def list(self):
            self.list_called = True
            return SimpleNamespace(data=[])

    models_obj = _FallbackModels()
    reply_fallback = asyncio.run(
        llm_client.test_image_connection(active, client_factory=lambda _s: SimpleNamespace(models=models_obj))
    )
    assert models_obj.list_called is True
    assert "接口鉴权通过" in reply_fallback

    class _ListedModelsMismatch:
        async def retrieve(self, _model_name):
            raise not_found

        async def list(self):
            return SimpleNamespace(
                data=[SimpleNamespace(id="gpt-image-2.5"), SimpleNamespace(id="gpt-image-2.6")]
            )

    with pytest.raises(LLMClientError) as mismatch_err:
        asyncio.run(
            llm_client.test_image_connection(
                active,
                client_factory=lambda _s: SimpleNamespace(models=_ListedModelsMismatch()),
            )
        )
    assert mismatch_err.value.status_code == 400
    assert "gpt-image-2.5" in mismatch_err.value.message


def test_prompt_token_optimizations_and_max_tokens():
    settings = LLMSettings(
        base_url="https://api.deepseek.com/v1",
        api_key="sk-test-123",
        model="deepseek-chat",
        temperature=0.6,
        timeout_seconds=30.0,
    )
    valid_panel = (
        '{"panel_index": 1, "title": "红烛惊醒", "hook_role": "开场", '
        '"shot_type": "中景", "emotion": "冷冽", "action_description": "睁眼看穿茶汤", '
        '"dialogue_caption": "这杯茶我不喝", "image_prompt": "chibi ancient, no text"}'
    )
    completions = _FakeCompletions([valid_panel])
    asyncio.run(
        generate_structured(
            "sys",
            "usr",
            PanelLLMOutput,
            settings,
            max_tokens=900,
            client_factory=_fake_factory(completions),
        )
    )
    assert completions.calls[0]["max_tokens"] == 900

    analyze_req = NovelInputRequest(novel_text="独特的原文线索段落" + ("剧情" * 35), crm_stage="acquisition", panel_count=4)
    _, a_usr = build_analyze_prompts(analyze_req)
    assert a_usr.index("【小说正文】") < a_usr.index("【配置参数】")

    hook = HookPlan(
        id="h1",
        name="反杀流",
        angle="开门见山",
        opening_hook="开场即掀桌",
        escalation="对方惊慌",
        cliffhanger="大佬入场",
        why_fit_crm="多余解释",
        selected_climax_ids=["c1"],
    )
    climax = ClimaxCandidate(
        id="c1",
        title="当众退婚",
        category="打脸爽点",
        score=96,
        source_quote="这茶我不喝",
        reason="爽感解释字段",
        recommended_for_stage=True,
    )
    char = CharacterProfile(name="苏锦宁", role="主角", traits="清醒", relationship="退婚")
    lock = CharacterVisualLock(
        character_name="苏锦宁",
        role="主角",
        appearance="杏眼",
        outfit="大红嫁衣",
        hairstyle_accessories="凤冠",
        color_palette="朱红+黑",
        fixed_prompt_anchor="crimson wedding robe",
    )
    long_raw = "长原文无需再次塞入分镜" + ("正文" * 60)
    comic_req = GenerateComicRequest(
        novel_text=long_raw,
        novel_title="退婚记",
        target_audience="18-30 女性",
        crm_stage="acquisition",
        visual_style="全彩条漫",
        panel_count=3,
        chapter_summary="摘要版本剧情",
        characters=[char],
        selected_hook=hook,
        selected_climaxes=[climax],
    )
    _, c_usr = build_comic_prompts(comic_req)
    assert '"negative_prompt"' not in c_usr
    assert "长原文无需再次塞入分镜" not in c_usr
    assert "摘要版本剧情" in c_usr

    panel1 = StoryboardPanel(
        panel_index=1,
        title="第1格",
        hook_role="开场",
        shot_type="特写",
        emotion="冷冽",
        action_description="放下茶盏",
        dialogue_caption="我不喝",
        image_prompt="TARGET_OR_P1_PROMPT_ONLY",
        negative_prompt="bad anatomy",
        phase2_spec=Phase2ImageSlot(status="generated", reference_panel_index=None, image_url="/x.png", overlay_text="我不喝"),
    )
    panel2 = StoryboardPanel(
        panel_index=2,
        title="第2格",
        hook_role="反转",
        shot_type="全景",
        emotion="惊愕",
        action_description="撕碎婚书",
        dialogue_caption="高攀不起",
        image_prompt="OTHER_PANEL_HEAVY_IMAGE_PROMPT",
        negative_prompt="bad anatomy",
        phase2_spec=Phase2ImageSlot(status="generated", reference_panel_index=1, image_url="/y.png", overlay_text="高攀不起"),
    )
    single_req = GenerateComicRequest(
        novel_text=long_raw,
        novel_title="退婚记",
        target_audience="18-30 女性",
        crm_stage="acquisition",
        visual_style="全彩条漫",
        panel_count=3,
        characters=[char],
        selected_hook=hook,
        selected_climaxes=[climax],
        single_panel_index=1,
        existing_character_lock=[lock],
        existing_panels=[panel1, panel2],
    )
    _, s_usr = build_single_panel_prompts(single_req)
    assert "TARGET_OR_P1_PROMPT_ONLY" in s_usr
    assert "OTHER_PANEL_HEAVY_IMAGE_PROMPT" not in s_usr
    assert "phase2_spec" not in s_usr
    assert '"negative_prompt"' not in s_usr

    copy_req = GenerateCopyRequest(
        novel_text=long_raw,
        novel_title="退婚记",
        target_audience="18-30 女性",
        crm_stage="acquisition",
        channels=["douyin"],
        panel_count=3,
        core_conflict="退婚风波",
        selected_hook=hook,
        selected_climaxes=[climax],
    )
    _, cp_usr = build_copy_prompts(copy_req, resolve_channels("acquisition", ["douyin"]))
    assert 'douyin 的 body 请直接留空字符串 ""' in cp_usr
    assert "多余解释" not in cp_usr


def test_parse_and_validate_repairs_unescaped_quotes_and_trailing_commas():
    broken = (
        '{"panel_index": 1, "title": "反杀", "hook_role": "开场", '
        '"shot_type": "中景", "emotion": "冷冽", '
        '"action_description": "他冷笑说："这茶我不喝",随后起身。\n她喊了句"别走":门已关上。", '
        '"dialogue_caption": "她说："滚出去"", '
        '"image_prompt": "chibi, no text",}'
    )
    parsed = llm_client.parse_and_validate(broken, PanelLLMOutput)
    assert parsed.panel_index == 1
    assert '这茶我不喝' in parsed.action_description
    assert '别走' in parsed.action_description
    assert '滚出去' in parsed.dialogue_caption

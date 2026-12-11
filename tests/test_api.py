"""End-to-end FastAPI endpoint tests for offline preview and mocked live pipelines."""

from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

from fastapi.testclient import TestClient
from PIL import Image

from backend import image_service
from backend.main import app
from backend.sample_data import SAMPLE_NOVELS
from backend.schemas import (
    AnalyzeLLMOutput,
    ChannelCopyLLMOutput,
    CharacterProfile,
    CharacterVisualLock,
    ClimaxCandidate,
    ComicLLMOutput,
    CopyLLMOutput,
    HookPlan,
    PanelLLMOutput,
)

client = TestClient(app)


def test_root_and_metadata_endpoints(monkeypatch, tmp_path: Path):
    monkeypatch.setattr("backend.config.ENV_PATH", tmp_path / "nonexistent.env")
    monkeypatch.delenv("IMAGE_BASE_URL", raising=False)
    monkeypatch.delenv("IMAGE_MODEL", raising=False)

    root_res = client.get("/")
    assert root_res.status_code == 200
    assert "番茄小说 CRM" in root_res.text
    assert "古言 · 重生复仇" not in root_res.text
    assert "福利权益" in root_res.text
    assert "https://api.openai.com/v1" in root_res.text
    assert "gpt-6.1-terra" in root_res.text
    assert "deepseek-flash" in root_res.text
    assert "生图模型" in root_res.text

    health_res = client.get("/api/health")
    assert health_res.status_code == 200
    health = health_res.json()
    assert health["status"] == "ok"
    assert health["phase"] == "phase2"
    assert "api_key" not in health
    assert "image_configured" in health
    assert health["default_image_base_url"] == "https://api.openai.com/v1"
    assert health["default_image_model"] == "gpt-image-1"

    meta_res = client.get("/api/metadata")
    assert meta_res.status_code == 200
    meta = meta_res.json()
    assert len(meta["crm_stages"]) == 3
    assert all(len(st.get("sub_scenarios") or []) >= 2 for st in meta["crm_stages"])
    assert all(
        sub.get("scenario_id") and sub.get("trigger") and sub.get("kpi")
        for st in meta["crm_stages"]
        for sub in st["sub_scenarios"]
    )
    assert len(meta["channels"]) == 8
    assert all(ch.get("format_label") and ch.get("media_type") for ch in meta["channels"])
    assert len(meta["audience_profiles"]) == 4
    assert all(a.get("audience_id") and a.get("focus") and a.get("tone") for a in meta["audience_profiles"])
    assert len(meta["sample_novels"]) == 3
    assert len(meta["visual_styles"]) == 5
    assert len(meta["offer_presets"]) == 4


def test_live_analyze_without_key_returns_400(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "")
    monkeypatch.setenv("LLM_BASE_URL", "https://api.deepseek.com/v1")

    res = client.post(
        "/api/analyze",
        json={
            "novel_text": SAMPLE_NOVELS[0]["text"],
            "crm_stage": "acquisition",
        },
    )
    assert res.status_code == 400
    assert "API Key" in res.json()["detail"]


def test_demo_two_step_and_dual_track_all_crm_stages():
    sample = SAMPLE_NOVELS[0]

    # Step 1: Analyze without passing genre
    analyze_res = client.post(
        "/api/demo/analyze",
        json={
            "novel_text": sample["text"],
            "novel_title": sample["title"],
            "target_audience": sample["target_audience"],
            "crm_stage": "acquisition",
            "panel_count": 4,
        },
    )
    assert analyze_res.status_code == 200
    analysis = analyze_res.json()
    assert analysis["mode"] == "mock_preview"
    assert analysis["inferred_genre"]
    assert analysis["suggested_visual_style"]
    assert len(analysis["climaxes"]) >= 3
    assert len(analysis["hook_plans"]) >= 1

    selected_hook = analysis["hook_plans"][0]
    selected_climaxes = analysis["climaxes"][:2]

    # Track A: Full Comic Storyboard + Single Panel Rewrite
    comic_req = {
        "novel_text": sample["text"],
        "novel_title": analysis["inferred_title"],
        "genre": analysis["inferred_genre"],
        "target_audience": sample["target_audience"],
        "crm_stage": "acquisition",
        "visual_style": analysis["suggested_visual_style"],
        "panel_count": 4,
        "content_format": "30 秒短视频",
        "characters": analysis["characters"],
        "selected_hook": selected_hook,
        "selected_climaxes": selected_climaxes,
    }
    comic_res = client.post("/api/demo/comic", json=comic_req)
    assert comic_res.status_code == 200
    comic = comic_res.json()
    assert len(comic["panels"]) == 4
    assert comic["panels"][0]["phase2_spec"]["reference_panel_index"] is None
    assert comic["panels"][1]["phase2_spec"]["reference_panel_index"] == 1
    assert comic["panels"][3]["phase2_spec"]["status"] == "ready_for_phase2"

    # Single-panel rewrite keeps others intact
    rewrite_req = {
        **comic_req,
        "single_panel_index": 2,
        "existing_character_lock": comic["character_lock"],
        "existing_panels": comic["panels"],
    }
    rewrite_res = client.post("/api/demo/comic", json=rewrite_req)
    assert rewrite_res.status_code == 200
    rewritten = rewrite_res.json()
    assert "已精修" in rewritten["panels"][1]["title"]
    assert rewritten["panels"][0]["title"] == comic["panels"][0]["title"]

    # Track B: Test all 3 CRM stages return distinct stage-specific channels & pass compliance
    expected_channels = {
        "acquisition": ["douyin", "xiaohongshu", "wechat_oa"],
        "recall": ["app_push", "sms", "wechat_group"],
        "conversion": ["in_app_modal", "chapter_end_guide"],
    }
    for sample_item in SAMPLE_NOVELS:
        s_analyze = client.post(
            "/api/demo/analyze",
            json={
                "novel_text": sample_item["text"],
                "novel_title": sample_item["title"],
                "target_audience": sample_item["target_audience"],
                "crm_stage": "acquisition",
                "panel_count": 4,
            },
        )
        assert s_analyze.status_code == 200
        s_data = s_analyze.json()
        for stage, expected in expected_channels.items():
            for offer in ("无福利", "前几章限免"):
                copy_res = client.post(
                    "/api/demo/copy",
                    json={
                        "novel_text": sample_item["text"],
                        "novel_title": s_data["inferred_title"],
                        "genre": s_data["inferred_genre"],
                        "target_audience": sample_item["target_audience"],
                        "crm_stage": stage,
                        "channels": [],
                        "panel_count": 4,
                        "core_conflict": s_data["core_conflict"],
                        "selected_hook": s_data["hook_plans"][0],
                        "selected_climaxes": s_data["climaxes"][:2],
                        "storyboard_panels": comic["panels"],
                        "offer_incentive": offer,
                    },
                )
                assert copy_res.status_code == 200
                copy_data = copy_res.json()
                assert [c["channel_id"] for c in copy_data["channel_copies"]] == expected
                for item in copy_data["channel_copies"]:
                    assert item["compliance"]["passed"] is True, f"{sample_item['id']}/{stage}/{offer}/{item['channel_id']} failed: {item['compliance']}"
                    if item["channel_id"] == "douyin":
                        assert item["media_type"] == "video"
                        assert len(item["video_segments"]) == 4
                    if item["channel_id"] == "sms":
                        assert len(item["body"]) <= 70
                    for cliché in ("前3秒", "前 3 秒", "接着更绝的是", "换作别人早就"):
                        assert cliché not in item["body"], f"Mechanical phrase {cliché} found in {sample_item['id']}/{item['channel_id']}"


def test_live_endpoints_with_mocked_llm_client(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(image_service, "OUTPUTS_DIR", tmp_path)
    async def fake_generate_structured(system_prompt, user_prompt, response_model, settings, **kwargs):
        if response_model is AnalyzeLLMOutput:
            return AnalyzeLLMOutput(
                inferred_title="测试书名",
                inferred_genre="都市 · 职场商战",
                suggested_visual_style="全彩条漫",
                chapter_summary="摘要",
                core_conflict="核心矛盾",
                characters=[CharacterProfile(name="林舟", role="主角", traits="冷静", relationship="对抗总监")],
                climaxes=[
                    ClimaxCandidate(
                        id="c1",
                        title="十秒报警",
                        category="打脸爽点",
                        score=95,
                        source_quote="大屏变红",
                        reason="爽感强",
                        recommended_for_stage=True,
                    )
                ],
                hook_plans=[
                    HookPlan(
                        id="h1",
                        name="方案一",
                        angle="反杀",
                        opening_hook="开场",
                        escalation="升级",
                        cliffhanger="断章",
                        why_fit_crm="匹配召回",
                        selected_climax_ids=["c1"],
                    )
                ],
            )
        if response_model is ComicLLMOutput:
            return ComicLLMOutput(
                comic_title="测试条漫",
                story_arc_summary="三格反转",
                consistency_strategy="第1格参考",
                character_lock=[
                    CharacterVisualLock(
                        character_name="林舟",
                        role="主角",
                        appearance="冷峻",
                        outfit="深灰西装",
                        hairstyle_accessories="银框眼镜",
                        color_palette="灰黑",
                        fixed_prompt_anchor="charcoal suit glasses",
                    )
                ],
                panels=[
                    PanelLLMOutput(
                        panel_index=i,
                        title=f"格{i}",
                        hook_role="钩子",
                        shot_type="中景",
                        emotion="冷静",
                        action_description="动作描述",
                        dialogue_caption=f"台词{i}",
                        image_prompt="prompt no text 无文字",
                    )
                    for i in range(1, 4)
                ],
            )
        if response_model is CopyLLMOutput:
            return CopyLLMOutput(
                strategy_rationale="召回策略",
                cta_framework=["回顾", "福利", "点击"],
                channel_copies=[
                    ChannelCopyLLMOutput(
                        channel_id="app_push",
                        channel_name="App Push",
                        title="别走！反杀刚开始",
                        body="限免券到账，快看他如何翻盘",
                        hashtags=[],
                        cta="点此直达",
                        extra_fields={"deep_link_tip": "跳第2章"},
                    )
                ],
            )
        raise AssertionError(f"Unexpected model {response_model}")

    async def fake_test_connection(settings):
        return "OK"

    async def fake_test_image_connection(settings):
        return f"模型 {settings.model} 可访问（规格 {settings.size} / {settings.quality}）"

    monkeypatch.setattr("backend.main.generate_structured", fake_generate_structured)
    monkeypatch.setattr("backend.main.test_connection", fake_test_connection)
    monkeypatch.setattr("backend.main.test_image_connection", fake_test_image_connection)

    override = {"base_url": "https://api.deepseek.com/v1", "api_key": "sk-live-test", "model": "deepseek-chat"}

    cfg_res = client.post("/api/config/test", json={"llm_override": override})
    assert cfg_res.status_code == 200
    assert cfg_res.json()["ok"] is True

    img_cfg_res = client.post(
        "/api/image/config/test",
        json={
            "image_override": {
                "base_url": "https://api.openai.com/v1",
                "api_key": "sk-img-test",
                "model": "gpt-image-1",
                "size": "1024x1536",
                "quality": "high",
            }
        },
    )
    assert img_cfg_res.status_code == 200
    img_cfg_data = img_cfg_res.json()
    assert img_cfg_data["ok"] is True
    assert img_cfg_data["model"] == "gpt-image-1"
    assert img_cfg_data["size"] == "1024x1536"

    a_res = client.post(
        "/api/analyze",
        json={"novel_text": SAMPLE_NOVELS[1]["text"], "crm_stage": "recall", "panel_count": 3, "llm_override": override},
    )
    assert a_res.status_code == 200
    a_data = a_res.json()
    assert a_data["mode"] == "live"

    c_res = client.post(
        "/api/generate/comic",
        json={
            "novel_text": SAMPLE_NOVELS[1]["text"],
            "novel_title": a_data["inferred_title"],
            "genre": "都市 · 逆袭打脸",
            "target_audience": "18-30 男性",
            "crm_stage": "recall",
            "visual_style": "现代都市漫",
            "panel_count": 3,
            "content_format": "60 秒口播",
            "characters": a_data["characters"],
            "selected_hook": a_data["hook_plans"][0],
            "selected_climaxes": a_data["climaxes"],
            "llm_override": override,
        },
    )
    assert c_res.status_code == 200
    assert len(c_res.json()["panels"]) == 3

    import base64

    buf = BytesIO()
    Image.new("RGB", (64, 64), (100, 50, 80)).save(buf, format="PNG")
    fake_b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    class _FakeImages:
        async def generate(self, **kwargs):
            return SimpleNamespace(data=[SimpleNamespace(b64_json=fake_b64, revised_prompt="gen")])

        async def edit(self, **kwargs):
            return SimpleNamespace(data=[SimpleNamespace(b64_json=fake_b64, revised_prompt="edit")])

    monkeypatch.setattr(
        image_service,
        "_default_client_factory",
        lambda _s: SimpleNamespace(images=_FakeImages()),
    )

    # Missing key returns 400
    monkeypatch.setenv("IMAGE_API_KEY", "")
    img_missing_res = client.post(
        "/api/generate/comic-images",
        json={
            "panels": c_res.json()["panels"],
            "character_lock": c_res.json()["character_lock"],
            "visual_style": "现代都市漫",
        },
    )
    assert img_missing_res.status_code == 400

    # Live mocked batch image generation + PNG file serving
    img_res = client.post(
        "/api/generate/comic-images",
        json={
            "panels": c_res.json()["panels"],
            "character_lock": c_res.json()["character_lock"],
            "visual_style": "现代都市漫",
            "comic_title": "测试条漫",
            "batch_id": "api-live-test",
            "image_override": {
                "base_url": "https://api.openai.com/v1",
                "api_key": "sk-img-test",
                "model": "gpt-image-1",
                "size": "1024x1024",
                "quality": "medium",
            },
        },
    )
    assert img_res.status_code == 200
    img_data = img_res.json()
    assert img_data["mode"] == "live"
    assert img_data["succeeded_count"] == 3
    assert img_data["failed_count"] == 0
    assert img_data["consistency_used"] == "reference_edit"
    assert img_data["stitched_image_url"] is not None
    panel_url = img_data["panels"][0]["phase2_spec"]["image_url"].split("?")[0]
    strip_url = img_data["stitched_image_url"].split("?")[0]

    panel_file_res = client.get(panel_url)
    assert panel_file_res.status_code == 200
    assert panel_file_res.content[:4] == b"\x89PNG"

    strip_file_res = client.get(strip_url)
    assert strip_file_res.status_code == 200
    assert strip_file_res.content[:4] == b"\x89PNG"

    # Demo Phase 2 image preview + stitch endpoint
    demo_img_res = client.post(
        "/api/demo/comic-images",
        json={
            "panels": c_res.json()["panels"],
            "character_lock": c_res.json()["character_lock"],
            "visual_style": "现代都市漫",
            "comic_title": "离线预览条漫",
            "batch_id": "api-demo-test",
        },
    )
    assert demo_img_res.status_code == 200
    demo_img_data = demo_img_res.json()
    assert demo_img_data["mode"] == "mock_preview"
    assert demo_img_data["succeeded_count"] == 3
    demo_strip_url = demo_img_data["stitched_image_url"].split("?")[0]
    assert client.get(demo_strip_url).content[:4] == b"\x89PNG"

    # Streaming endpoints (missing key returns 400; mocked live & demo return NDJSON)
    import json as _json

    stream_missing_res = client.post(
        "/api/generate/comic-images/stream",
        json={
            "panels": c_res.json()["panels"],
            "character_lock": c_res.json()["character_lock"],
            "visual_style": "现代都市漫",
        },
    )
    assert stream_missing_res.status_code == 400

    with client.stream(
        "POST",
        "/api/generate/comic-images/stream",
        json={
            "panels": c_res.json()["panels"],
            "character_lock": c_res.json()["character_lock"],
            "visual_style": "现代都市漫",
            "comic_title": "流式测试条漫",
            "batch_id": "api-live-stream",
            "image_override": {
                "base_url": "https://api.openai.com/v1",
                "api_key": "sk-img-test",
                "model": "gpt-image-2.5",
                "size": "1024x1024",
                "quality": "medium",
            },
        },
    ) as stream_res:
        assert stream_res.status_code == 200
        assert "application/x-ndjson" in stream_res.headers.get("content-type", "")
        stream_events = [_json.loads(line) for line in stream_res.iter_lines() if line]

    assert stream_events[0]["type"] == "batch_started"
    assert sum(1 for e in stream_events if e["type"] == "panel_done") == 3
    assert any(e["type"] == "stitching" for e in stream_events)
    assert stream_events[-1]["type"] == "completed"
    assert stream_events[-1]["result"]["succeeded_count"] == 3
    stream_strip_url = stream_events[-1]["result"]["stitched_image_url"].split("?")[0]
    assert client.get(stream_strip_url).content[:4] == b"\x89PNG"

    with client.stream(
        "POST",
        "/api/demo/comic-images/stream",
        json={
            "panels": c_res.json()["panels"],
            "character_lock": c_res.json()["character_lock"],
            "visual_style": "现代都市漫",
            "comic_title": "离线流式测试",
            "batch_id": "api-demo-stream",
        },
    ) as demo_stream_res:
        assert demo_stream_res.status_code == 200
        demo_events = [_json.loads(line) for line in demo_stream_res.iter_lines() if line]
    assert demo_events[0]["type"] == "batch_started"
    assert sum(1 for e in demo_events if e["type"] == "panel_done") == 3
    assert demo_events[-1]["type"] == "completed"

    cp_res = client.post(
        "/api/generate/copy",
        json={
            "novel_text": SAMPLE_NOVELS[1]["text"],
            "novel_title": a_data["inferred_title"],
            "genre": a_data["inferred_genre"],
            "target_audience": "18-30 男性",
            "crm_stage": "recall",
            "channels": ["app_push"],
            "content_format": "60 秒口播",
            "core_conflict": a_data["core_conflict"],
            "selected_hook": a_data["hook_plans"][0],
            "selected_climaxes": a_data["climaxes"],
            "offer_incentive": "前几章限免",
            "llm_override": override,
        },
    )
    assert cp_res.status_code == 200
    cp_data = cp_res.json()
    assert cp_data["mode"] == "live"
    assert cp_data["channel_copies"][0]["compliance"]["passed"] is True

    # Calling the same mocked output under "无福利" should trigger the guardrail warning
    blocked_res = client.post(
        "/api/generate/copy",
        json={
            "novel_text": SAMPLE_NOVELS[1]["text"],
            "novel_title": a_data["inferred_title"],
            "genre": a_data["inferred_genre"],
            "target_audience": "18-30 男性",
            "crm_stage": "recall",
            "channels": ["app_push"],
            "content_format": "60 秒口播",
            "core_conflict": a_data["core_conflict"],
            "selected_hook": a_data["hook_plans"][0],
            "selected_climaxes": a_data["climaxes"],
            "offer_incentive": "无福利",
            "llm_override": override,
        },
    )
    assert blocked_res.status_code == 200
    assert blocked_res.json()["channel_copies"][0]["compliance"]["passed"] is False
    assert any("未配置福利" in w for w in blocked_res.json()["channel_copies"][0]["compliance"]["warnings"])

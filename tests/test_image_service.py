"""Unit tests for Phase 2 OpenAI image generation, reference consistency, and strip stitching."""

from __future__ import annotations

import asyncio
import base64
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import httpx
from openai import APIStatusError, BadRequestError
from PIL import Image
import pytest

from backend import image_service
from backend.config import ImageSettings
from backend.llm_client import LLMClientError, MissingAPIKeyError
from backend.schemas import (
    CharacterVisualLock,
    GenerateComicImagesRequest,
    Phase2ImageSlot,
    StoryboardPanel,
)


def _make_png_bytes(color: tuple[int, int, int] = (40, 80, 140), size: tuple[int, int] = (64, 64)) -> bytes:
    buf = BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return buf.getvalue()


def _sample_panels(count: int = 3) -> list[StoryboardPanel]:
    return [
        StoryboardPanel(
            panel_index=i,
            title=f"第{i}格标题",
            hook_role="钩子",
            shot_type="中景",
            emotion="冷冽",
            action_description=f"第{i}格人物动作与光影场景描述",
            dialogue_caption=f"这是第{i}格的一句中文台词测试",
            image_prompt=f"panel {i} dramatic scene, no text",
            negative_prompt="text, watermark",
            phase2_spec=Phase2ImageSlot(
                status="ready_for_phase2",
                reference_panel_index=None if i == 1 else 1,
                image_url=None,
                overlay_text=f"这是第{i}格的一句中文台词测试",
            ),
        )
        for i in range(1, count + 1)
    ]


def _sample_locks() -> list[CharacterVisualLock]:
    return [
        CharacterVisualLock(
            character_name="沈清棠",
            role="主角",
            appearance="杏眼冷冽",
            outfit="正红嫁衣",
            hairstyle_accessories="金凤钗",
            color_palette="朱红+鎏金",
            fixed_prompt_anchor="young woman in crimson embroidered wedding robe with golden phoenix hairpin",
        )
    ]


def test_apply_ai_watermark_preserves_dimensions_and_marks_top_right():
    raw = _make_png_bytes((220, 220, 220), size=(512, 512))
    marked = image_service.apply_ai_watermark(raw)
    assert marked != raw
    with Image.open(BytesIO(marked)) as img:
        assert img.size == (512, 512)
        # Top-right corner region should contain darkened pill pixels
        crop = img.crop((360, 0, 512, 64))
        assert min(px[0] for px in crop.getdata()) < 160


def test_normalize_image_params_per_model_family():
    assert image_service.normalize_image_params("gpt-image-1", "1024x1536", "high") == ("1024x1536", "high")
    assert image_service.normalize_image_params("gpt-image-1.5", "invalid", "hd") == ("1024x1024", "medium")
    assert image_service.normalize_image_params("dall-e-3", "1024x1536", "medium") == ("1024x1792", "standard")
    assert image_service.normalize_image_params("dall-e-3", "1536x1024", "high") == ("1792x1024", "hd")


def test_resolve_output_file_blocks_path_traversal(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(image_service, "OUTPUTS_DIR", tmp_path)
    valid = image_service.resolve_output_file("comic-abc123", "panel_1.png")
    assert valid == (tmp_path / "comic-abc123" / "panel_1.png").resolve()

    with pytest.raises(ValueError):
        image_service.resolve_output_file("../etc", "panel_1.png")

    with pytest.raises(ValueError):
        image_service.resolve_output_file("comic-abc123", "../../secret.png")

    with pytest.raises(ValueError):
        image_service.resolve_output_file("comic-abc123", "panel_1.jpg")


def test_generate_comic_images_missing_key_raises():
    settings = ImageSettings(
        base_url="https://api.openai.com/v1",
        api_key="your_image_api_key_here",
        model="gpt-image-1",
        size="1024x1024",
        quality="medium",
        timeout_seconds=30.0,
    )
    req = GenerateComicImagesRequest(panels=_sample_panels(2), character_lock=_sample_locks())
    with pytest.raises(MissingAPIKeyError):
        asyncio.run(image_service.generate_comic_images(req, settings))


def test_generate_comic_images_with_reference_edit_and_single_redraw(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(image_service, "OUTPUTS_DIR", tmp_path)
    png_b64_1 = base64.b64encode(_make_png_bytes((180, 40, 40))).decode("ascii")
    png_b64_2 = base64.b64encode(_make_png_bytes((40, 120, 180))).decode("ascii")

    generate_calls = []
    edit_calls = []

    class _FakeImages:
        async def generate(self, **kwargs):
            generate_calls.append(kwargs)
            return SimpleNamespace(data=[SimpleNamespace(b64_json=png_b64_1, revised_prompt="gen revised")])

        async def edit(self, **kwargs):
            edit_calls.append(kwargs)
            return SimpleNamespace(data=[SimpleNamespace(b64_json=png_b64_2, revised_prompt="edit revised")])

    settings = ImageSettings(
        base_url="https://api.openai.com/v1",
        api_key="sk-img-live",
        model="gpt-image-1",
        size="1024x1536",
        quality="medium",
        timeout_seconds=30.0,
    )
    req = GenerateComicImagesRequest(
        panels=_sample_panels(3),
        character_lock=_sample_locks(),
        visual_style="全彩条漫",
        comic_title="测试漫画",
        batch_id="batch-test-01",
    )

    res = asyncio.run(
        image_service.generate_comic_images(
            req,
            settings,
            client_factory=lambda _s: SimpleNamespace(images=_FakeImages()),
        )
    )

    assert res.mode == "live"
    assert res.batch_id == "batch-test-01"
    assert res.succeeded_count == 3
    assert res.failed_count == 0
    assert res.consistency_used == "reference_edit"
    assert res.stitched_image_url is not None
    # Panel 1 used images.generate (without response_format for gpt-image-1); Panels 2 & 3 used images.edit
    assert len(generate_calls) == 1
    assert "response_format" not in generate_calls[0]
    assert len(edit_calls) == 2
    assert edit_calls[0]["image"][0] == "panel_1.png"
    assert (tmp_path / "batch-test-01" / "panel_1.png").exists()
    assert (tmp_path / "batch-test-01" / "strip.png").exists()
    with Image.open(tmp_path / "batch-test-01" / "strip.png") as strip_img:
        assert strip_img.width == 1024
        assert strip_img.height > 400

    # Single-panel redraw of Panel 2 reuses existing Panel 1 reference without regenerating Panel 1
    generate_calls.clear()
    edit_calls.clear()
    redraw_req = GenerateComicImagesRequest(
        panels=res.panels,
        character_lock=_sample_locks(),
        visual_style="全彩条漫",
        comic_title="测试漫画",
        batch_id="batch-test-01",
        target_panel_indices=[2],
    )
    redraw_res = asyncio.run(
        image_service.generate_comic_images(
            redraw_req,
            settings,
            client_factory=lambda _s: SimpleNamespace(images=_FakeImages()),
        )
    )
    assert len(generate_calls) == 0
    assert len(edit_calls) == 1
    assert redraw_res.succeeded_count == 3


def test_edit_404_fallback_to_generate_and_partial_failure(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(image_service, "OUTPUTS_DIR", tmp_path)
    png_b64 = base64.b64encode(_make_png_bytes((20, 140, 90))).decode("ascii")

    req_http = httpx.Request("POST", "https://api.openai.com/v1/images/edits")
    resp_404 = httpx.Response(404, request=req_http)
    not_found_err = APIStatusError("edits endpoint unsupported", response=resp_404, body=None)
    bad_req = BadRequestError("safety rejected", response=httpx.Response(400, request=req_http), body=None)

    call_idx = {"n": 0}

    class _FallbackImages:
        async def edit(self, **kwargs):
            raise not_found_err

        async def generate(self, **kwargs):
            call_idx["n"] += 1
            if call_idx["n"] == 3:
                raise bad_req
            return SimpleNamespace(data=[SimpleNamespace(b64_json=png_b64, revised_prompt=None)])

    settings = ImageSettings(
        base_url="https://proxy.example.com/v1",
        api_key="sk-proxy",
        model="gpt-image-1.5",
        size="1024x1024",
        quality="medium",
        timeout_seconds=30.0,
    )
    req = GenerateComicImagesRequest(
        panels=_sample_panels(3),
        character_lock=_sample_locks(),
        batch_id="batch-fallback-01",
    )

    res = asyncio.run(
        image_service.generate_comic_images(
            req,
            settings,
            client_factory=lambda _s: SimpleNamespace(images=_FallbackImages()),
        )
    )

    assert res.succeeded_count == 2
    assert res.failed_count == 1
    assert res.panels[0].phase2_spec.status == "generated"
    assert res.panels[1].phase2_spec.consistency_mode == "prompt_anchor_fallback"
    assert res.panels[2].phase2_spec.status == "failed"
    assert "400" in (res.panels[2].phase2_spec.error or "")
    assert res.stitched_image_url is not None


def test_dalle3_sends_mapped_size_quality_and_b64_format(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(image_service, "OUTPUTS_DIR", tmp_path)
    png_b64 = base64.b64encode(_make_png_bytes()).decode("ascii")
    seen_kwargs = []

    class _DalleImages:
        async def generate(self, **kwargs):
            seen_kwargs.append(kwargs)
            return SimpleNamespace(data=[SimpleNamespace(b64_json=png_b64, revised_prompt="dalle3")])

    settings = ImageSettings(
        base_url="https://api.openai.com/v1",
        api_key="sk-dalle",
        model="dall-e-3",
        size="1024x1536",
        quality="high",
        timeout_seconds=30.0,
    )
    req = GenerateComicImagesRequest(
        panels=_sample_panels(2),
        character_lock=_sample_locks(),
        batch_id="batch-dalle-01",
    )
    res = asyncio.run(
        image_service.generate_comic_images(
            req,
            settings,
            client_factory=lambda _s: SimpleNamespace(images=_DalleImages()),
        )
    )
    assert res.size_used == "1024x1792"
    assert res.quality_used == "hd"
    assert all(k.get("response_format") == "b64_json" for k in seen_kwargs)


def test_panel1_auth_error_fails_fast(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(image_service, "OUTPUTS_DIR", tmp_path)
    req_http = httpx.Request("POST", "https://api.openai.com/v1/images/generations")
    unauth = APIStatusError("invalid key", response=httpx.Response(401, request=req_http), body=None)
    calls = {"count": 0}

    class _FailImages:
        async def generate(self, **kwargs):
            calls["count"] += 1
            raise unauth

    settings = ImageSettings(
        base_url="https://api.openai.com/v1",
        api_key="sk-bad",
        model="gpt-image-1",
        size="1024x1024",
        quality="medium",
        timeout_seconds=30.0,
    )
    req = GenerateComicImagesRequest(panels=_sample_panels(4), batch_id="batch-auth-fail")
    with pytest.raises(LLMClientError) as exc_info:
        asyncio.run(
            image_service.generate_comic_images(
                req,
                settings,
                client_factory=lambda _s: SimpleNamespace(images=_FailImages()),
            )
        )
    assert exc_info.value.status_code == 400
    assert calls["count"] == 1


def test_full_concurrency_when_reference_consistency_disabled(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(image_service, "OUTPUTS_DIR", tmp_path)
    png_b64 = base64.b64encode(_make_png_bytes((60, 120, 200))).decode("ascii")
    state = {"active": 0, "max_active": 0}

    class _ConcurrentImages:
        async def generate(self, **kwargs):
            state["active"] += 1
            state["max_active"] = max(state["max_active"], state["active"])
            await asyncio.sleep(0.05)
            state["active"] -= 1
            return SimpleNamespace(data=[SimpleNamespace(b64_json=png_b64, revised_prompt="ok")])

    settings = ImageSettings(
        base_url="https://api.openai.com/v1",
        api_key="sk-concurrent",
        model="gpt-image-2.5",
        size="1024x1024",
        quality="medium",
        timeout_seconds=30.0,
    )
    req = GenerateComicImagesRequest(
        panels=_sample_panels(3),
        character_lock=_sample_locks(),
        batch_id="batch-full-concurrent",
        use_reference_consistency=False,
    )

    async def _collect():
        events = []
        async for ev in image_service.iter_generate_comic_images(
            req,
            settings,
            client_factory=lambda _s: SimpleNamespace(images=_ConcurrentImages()),
        ):
            events.append(ev)
        return events

    events = asyncio.run(_collect())
    assert state["max_active"] == 3
    started_ev = next(e for e in events if e["type"] == "batch_started")
    assert started_ev["panel1_first"] is False
    completed_ev = next(e for e in events if e["type"] == "completed")
    assert completed_ev["result"]["succeeded_count"] == 3


def test_stream_yields_panels_progressively_as_completed(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(image_service, "OUTPUTS_DIR", tmp_path)
    png_b64 = base64.b64encode(_make_png_bytes((200, 90, 40))).decode("ascii")

    class _ProgressiveImages:
        async def generate(self, **kwargs):
            return SimpleNamespace(data=[SimpleNamespace(b64_json=png_b64, revised_prompt="p1")])

        async def edit(self, **kwargs):
            prompt = kwargs.get("prompt", "")
            # Make Panel 2 slower than Panel 3 so Panel 3 finishes and streams first
            delay = 0.08 if "panel 2" in prompt else 0.01
            await asyncio.sleep(delay)
            return SimpleNamespace(data=[SimpleNamespace(b64_json=png_b64, revised_prompt="edit")])

    settings = ImageSettings(
        base_url="https://api.openai.com/v1",
        api_key="sk-stream",
        model="gpt-image-2.5",
        size="1024x1024",
        quality="medium",
        timeout_seconds=30.0,
    )
    req = GenerateComicImagesRequest(
        panels=_sample_panels(3),
        character_lock=_sample_locks(),
        batch_id="batch-stream-order",
        use_reference_consistency=True,
    )

    async def _collect():
        events = []
        async for ev in image_service.iter_generate_comic_images(
            req,
            settings,
            client_factory=lambda _s: SimpleNamespace(images=_ProgressiveImages()),
        ):
            events.append(ev)
        return events

    events = asyncio.run(_collect())
    types = [e["type"] for e in events]
    assert types[0] == "batch_started"
    assert events[0]["panel1_first"] is True
    done_order = [e["panel"]["panel_index"] for e in events if e["type"] == "panel_done"]
    assert done_order == [1, 3, 2]
    assert "stitching" in types
    assert types[-1] == "completed"
    assert events[-1]["result"]["succeeded_count"] == 3

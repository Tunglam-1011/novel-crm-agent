"""FastAPI application serving the Novel CRM Agent API and web frontend."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from backend.config import BASE_DIR, load_image_settings, load_llm_settings
from backend.crm_rules import (
    AUDIENCE_PROFILES,
    CHANNEL_SPECS,
    CRM_STAGES,
    FORBIDDEN_AD_WORDS,
    OFFER_PRESETS,
    UNAUTHORIZED_OFFER_WORDS,
    VISUAL_STYLES,
    get_stage_spec,
    list_sub_scenarios_for_stage,
    resolve_channels,
    validate_channel_copy,
)
from backend.image_service import (
    generate_comic_images,
    generate_demo_comic_images,
    iter_demo_comic_images,
    iter_generate_comic_images,
    resolve_output_file,
)
from backend.llm_client import LLMClientError, generate_structured, test_connection, test_image_connection
from backend.prompts.analyze_prompt import build_analyze_prompts
from backend.prompts.comic_prompt import build_comic_prompts, build_single_panel_prompts
from backend.prompts.copy_prompt import build_copy_prompts
from backend.sample_data import (
    SAMPLE_NOVELS,
    build_mock_analysis,
    build_mock_comic,
    build_mock_copy,
)
from backend.schemas import (
    AnalyzeLLMOutput,
    AnalyzeResponse,
    ChannelCopyItem,
    ComicLLMOutput,
    ComplianceReport,
    ConfigTestRequest,
    CopyLLMOutput,
    GenerateComicImagesRequest,
    GenerateComicImagesResponse,
    GenerateComicRequest,
    GenerateComicResponse,
    GenerateCopyRequest,
    GenerateCopyResponse,
    ImageConfigTestRequest,
    NovelInputRequest,
    PanelLLMOutput,
    Phase2ImageSlot,
    StoryboardPanel,
)

FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(
    title="Novel CRM Agent API",
    version="0.2.0",
    description="Phase 2 CRM Agent for novel climax extraction, OpenAI comic image rendering & stitching, and stage-specific CRM copy.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _resolve_override_settings(override):
    if override is None:
        return load_llm_settings()
    return load_llm_settings(
        override_base_url=override.base_url,
        override_api_key=override.api_key,
        override_model=override.model,
    )


def _resolve_image_settings(override):
    if override is None:
        return load_image_settings()
    return load_image_settings(
        override_base_url=override.base_url,
        override_api_key=override.api_key,
        override_model=override.model,
        override_size=override.size,
        override_quality=override.quality,
    )


def _to_storyboard_panel(raw: PanelLLMOutput) -> StoryboardPanel:
    return StoryboardPanel(
        panel_index=raw.panel_index,
        title=raw.title,
        hook_role=raw.hook_role,
        shot_type=raw.shot_type,
        emotion=raw.emotion,
        action_description=raw.action_description,
        dialogue_caption=raw.dialogue_caption,
        image_prompt=raw.image_prompt,
        negative_prompt=raw.negative_prompt,
        phase2_spec=Phase2ImageSlot(
            status="ready_for_phase2",
            reference_panel_index=None if raw.panel_index == 1 else 1,
            image_url=None,
            overlay_text=raw.dialogue_caption,
        ),
    )


@app.get("/api/health")
async def health_check():
    """Return runtime status and masked default LLM and reserved Phase 2 image configuration."""
    settings = load_llm_settings()
    image_settings = load_image_settings()
    return {
        "status": "ok",
        "phase": "phase2",
        "llm_configured": settings.is_configured,
        "default_base_url": settings.base_url,
        "default_model": settings.model,
        "image_configured": image_settings.is_configured,
        "default_image_base_url": image_settings.base_url,
        "default_image_model": image_settings.model,
        "default_image_size": image_settings.size,
        "default_image_quality": image_settings.quality,
    }


@app.get("/api/metadata")
async def get_metadata():
    """Return CRM stage definitions, channel specs, and built-in sample novels."""
    return {
        "crm_stages": [
            {
                "stage_id": spec.stage_id,
                "stage_label": spec.stage_label,
                "target_segment": spec.target_segment,
                "user_mindset": spec.user_mindset,
                "hook_selection_rule": spec.hook_selection_rule,
                "comic_breakpoint_rule": spec.comic_breakpoint_rule,
                "cta_framework": list(spec.cta_framework),
                "default_channels": list(spec.default_channels),
                "sub_scenarios": [
                    {
                        "scenario_id": sub.scenario_id,
                        "label": sub.label,
                        "trigger": sub.trigger,
                        "user_state": sub.user_state,
                        "strategy_hint": sub.strategy_hint,
                        "kpi": sub.kpi,
                    }
                    for sub in list_sub_scenarios_for_stage(spec.stage_id)
                ],
            }
            for spec in CRM_STAGES.values()
        ],
        "channels": [
            {
                "channel_id": ch.channel_id,
                "channel_name": ch.channel_name,
                "stage": ch.stage,
                "format_label": ch.format_label,
                "media_type": ch.media_type,
                "description": ch.description,
                "title_max_chars": ch.title_max_chars,
                "body_min_chars": ch.body_min_chars,
                "body_max_chars": ch.body_max_chars,
            }
            for ch in CHANNEL_SPECS.values()
        ],
        "sample_novels": SAMPLE_NOVELS,
        "audience_profiles": [
            {
                "audience_id": aud.audience_id,
                "label": aud.label,
                "focus": aud.focus,
                "tone": aud.tone,
                "avoid": aud.avoid,
            }
            for aud in AUDIENCE_PROFILES.values()
        ],
        "visual_styles": list(VISUAL_STYLES),
        "offer_presets": list(OFFER_PRESETS),
        "forbidden_ad_words": list(FORBIDDEN_AD_WORDS),
        "unauthorized_offer_words": list(UNAUTHORIZED_OFFER_WORDS),
    }


@app.post("/api/config/test")
async def verify_llm_config(req: ConfigTestRequest):
    """Test live connectivity against the configured OpenAI-compatible provider."""
    settings = _resolve_override_settings(req.llm_override)
    try:
        reply = await test_connection(settings)
    except LLMClientError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    return {
        "ok": True,
        "model": settings.model,
        "base_url": settings.base_url,
        "reply": reply,
    }


@app.post("/api/image/config/test")
async def verify_image_config(req: ImageConfigTestRequest):
    """Test live connectivity against the reserved Phase 2 OpenAI-compatible image endpoint."""
    settings = _resolve_image_settings(req.image_override)
    try:
        reply = await test_image_connection(settings)
    except LLMClientError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    return {
        "ok": True,
        "model": settings.model,
        "base_url": settings.base_url,
        "size": settings.size,
        "quality": settings.quality,
        "reply": reply,
    }


@app.post("/api/generate/comic-images", response_model=GenerateComicImagesResponse)
async def render_comic_images(req: GenerateComicImagesRequest):
    """Phase 2: Generate storyboard panel illustrations via OpenAI Images and stitch comic strip."""
    settings = _resolve_image_settings(req.image_override)
    try:
        return await generate_comic_images(req, settings)
    except LLMClientError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@app.post("/api/generate/comic-images/stream")
async def stream_comic_images(req: GenerateComicImagesRequest):
    """Phase 2 streaming endpoint: emit NDJSON progress events as each panel completes."""
    settings = _resolve_image_settings(req.image_override)
    if not settings.is_configured:
        raise HTTPException(
            status_code=400,
            detail="未检测到有效的生图 API Key。请在右上角“设置 -> 生图模型”填写 Key，或在 .env 中配置 IMAGE_API_KEY。",
        )

    async def _ndjson_stream():
        try:
            async for event in iter_generate_comic_images(req, settings):
                yield json.dumps(event, ensure_ascii=False) + "\n"
        except LLMClientError as exc:
            yield json.dumps(
                {"type": "error", "status_code": exc.status_code, "detail": exc.message},
                ensure_ascii=False,
            ) + "\n"

    return StreamingResponse(
        _ndjson_stream(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/api/demo/comic-images", response_model=GenerateComicImagesResponse)
async def demo_render_comic_images(req: GenerateComicImagesRequest):
    """Offline preview endpoint for Phase 2 panel rendering and vertical strip stitching."""
    return generate_demo_comic_images(req)


@app.post("/api/demo/comic-images/stream")
async def demo_stream_comic_images(req: GenerateComicImagesRequest):
    """Offline streaming preview endpoint emitting NDJSON progress events."""

    async def _demo_ndjson_stream():
        async for event in iter_demo_comic_images(req):
            yield json.dumps(event, ensure_ascii=False) + "\n"

    return StreamingResponse(
        _demo_ndjson_stream(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/outputs/comics/{batch_id}/{filename}")
async def serve_comic_output(batch_id: str, filename: str):
    """Serve generated panel or stitched comic strip PNGs safely from outputs/comics/."""
    try:
        file_path = resolve_output_file(batch_id, filename)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="Comic output image not found.")
    return FileResponse(file_path, media_type="image/png", headers={"Cache-Control": "no-store"})


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_novel(req: NovelInputRequest):
    """Stage 1: Parse novel text, rank climaxes, and propose CRM-aligned hook plans."""
    settings = _resolve_override_settings(req.llm_override)
    system_prompt, user_prompt = build_analyze_prompts(req)
    try:
        parsed = await generate_structured(system_prompt, user_prompt, AnalyzeLLMOutput, settings, max_tokens=2400)
    except LLMClientError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    sorted_climaxes = sorted(parsed.climaxes, key=lambda item: item.score, reverse=True)
    return AnalyzeResponse(
        mode="live",
        model_used=settings.model,
        crm_stage=req.crm_stage,
        inferred_title=req.novel_title or parsed.inferred_title,
        inferred_genre=parsed.inferred_genre,
        suggested_visual_style=parsed.suggested_visual_style,
        chapter_summary=parsed.chapter_summary,
        core_conflict=parsed.core_conflict,
        characters=parsed.characters,
        climaxes=sorted_climaxes,
        hook_plans=parsed.hook_plans,
    )


@app.post("/api/generate/comic", response_model=GenerateComicResponse)
async def generate_comic_track(req: GenerateComicRequest):
    """Track A: Generate character visual locks and Phase-2-ready storyboard panels."""
    settings = _resolve_override_settings(req.llm_override)

    if req.single_panel_index is not None and req.existing_panels and req.existing_character_lock:
        system_prompt, user_prompt = build_single_panel_prompts(req)
        try:
            updated_raw = await generate_structured(system_prompt, user_prompt, PanelLLMOutput, settings, max_tokens=800)
        except LLMClientError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

        updated_raw.panel_index = req.single_panel_index
        updated_panel = _to_storyboard_panel(updated_raw)
        merged_panels = []
        for panel in req.existing_panels:
            if panel.panel_index == req.single_panel_index:
                merged_panels.append(updated_panel)
            else:
                merged_panels.append(panel)

        return GenerateComicResponse(
            mode="live",
            model_used=settings.model,
            comic_title=req.novel_title,
            story_arc_summary=f"已对第 {req.single_panel_index} 格进行单独重写优化，其余分镜与角色锁定描述保持不变。",
            consistency_strategy="保留既有角色固定外观锚点（character_lock）及第 1 格定妆参考位。",
            character_lock=req.existing_character_lock,
            panels=merged_panels,
        )

    system_prompt, user_prompt = build_comic_prompts(req)
    try:
        parsed = await generate_structured(system_prompt, user_prompt, ComicLLMOutput, settings, max_tokens=3600)
    except LLMClientError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    sorted_panels = sorted(parsed.panels, key=lambda p: p.panel_index)[: req.panel_count]
    normalized_panels = []
    for idx, panel in enumerate(sorted_panels, start=1):
        panel.panel_index = idx
        normalized_panels.append(_to_storyboard_panel(panel))

    return GenerateComicResponse(
        mode="live",
        model_used=settings.model,
        comic_title=parsed.comic_title or req.novel_title,
        story_arc_summary=parsed.story_arc_summary,
        consistency_strategy=parsed.consistency_strategy,
        character_lock=parsed.character_lock,
        panels=normalized_panels,
    )


@app.post("/api/generate/copy", response_model=GenerateCopyResponse)
async def generate_copy_track(req: GenerateCopyRequest):
    """Track B: Generate CRM stage-specific multi-channel copy with deterministic compliance checks."""
    settings = _resolve_override_settings(req.llm_override)
    stage_spec = get_stage_spec(req.crm_stage)
    channel_specs = resolve_channels(req.crm_stage, req.channels)
    system_prompt, user_prompt = build_copy_prompts(req, channel_specs)

    try:
        parsed = await generate_structured(system_prompt, user_prompt, CopyLLMOutput, settings, max_tokens=2000)
    except LLMClientError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    returned_map: Dict[str, object] = {item.channel_id: item for item in parsed.channel_copies}
    final_items: list[ChannelCopyItem] = []

    for spec in channel_specs:
        raw_item = returned_map.get(spec.channel_id)
        if raw_item is None:
            continue
        segments = raw_item.video_segments if spec.channel_id == "douyin" else []
        body_text = (raw_item.body or "").strip()
        if spec.channel_id == "douyin" and segments and not body_text:
            body_text = "\n".join(seg.voiceover.strip() for seg in segments if seg.voiceover.strip())
        extra_texts = [seg.screen_text for seg in segments] + [seg.voiceover for seg in segments]
        passed, char_counts, warnings = validate_channel_copy(
            spec.channel_id,
            raw_item.title,
            body_text,
            raw_item.extra_fields,
            offer_incentive=req.offer_incentive,
            extra_texts=extra_texts if segments else None,
        )
        final_items.append(
            ChannelCopyItem(
                channel_id=spec.channel_id,
                channel_name=spec.channel_name,
                format_label=spec.format_label,
                media_type=spec.media_type,
                title=raw_item.title,
                body=body_text,
                hashtags=raw_item.hashtags,
                cta=raw_item.cta,
                extra_fields=raw_item.extra_fields,
                video_segments=segments,
                compliance=ComplianceReport(
                    passed=passed,
                    char_counts=char_counts,
                    warnings=warnings,
                ),
            )
        )

    if not final_items:
        raise HTTPException(
            status_code=502,
            detail="模型未按指定 channel_id 返回有效渠道文案，请点击重试。",
        )

    return GenerateCopyResponse(
        mode="live",
        model_used=settings.model,
        crm_stage=req.crm_stage,
        stage_label=stage_spec.stage_label,
        strategy_rationale=parsed.strategy_rationale,
        cta_framework=parsed.cta_framework or list(stage_spec.cta_framework),
        channel_copies=final_items,
    )


@app.post("/api/demo/analyze", response_model=AnalyzeResponse)
async def demo_analyze_novel(req: NovelInputRequest):
    """Offline preview endpoint for Stage 1 (explicitly marked mock_preview)."""
    return build_mock_analysis(req)


@app.post("/api/demo/comic", response_model=GenerateComicResponse)
async def demo_generate_comic(req: GenerateComicRequest):
    """Offline preview endpoint for Track A (explicitly marked mock_preview)."""
    return build_mock_comic(req)


@app.post("/api/demo/copy", response_model=GenerateCopyResponse)
async def demo_generate_copy(req: GenerateCopyRequest):
    """Offline preview endpoint for Track B (explicitly marked mock_preview)."""
    return build_mock_copy(req)


if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

    @app.get("/")
    async def serve_index():
        """Serve the single-page web application."""
        index_path = Path(FRONTEND_DIR) / "index.html"
        if not index_path.exists():
            raise HTTPException(status_code=404, detail="Frontend index.html not found.")
        return FileResponse(index_path)

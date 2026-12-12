"""Phase 2 OpenAI-compatible image generation, reference consistency, and comic strip stitching."""

from __future__ import annotations

import asyncio
import base64
from io import BytesIO
from pathlib import Path
import re
import time
from typing import Any, AsyncIterator, Callable, Optional
from uuid import uuid4

import httpx
from openai import APIConnectionError, APIStatusError, APITimeoutError, AsyncOpenAI, BadRequestError
from PIL import Image, ImageDraw, ImageFont

from backend.config import BASE_DIR, ImageSettings
from backend.llm_client import LLMClientError, MissingAPIKeyError, _close_client
from backend.schemas import (
    CharacterVisualLock,
    GenerateComicImagesRequest,
    GenerateComicImagesResponse,
    Phase2ImageSlot,
    StoryboardPanel,
)

OUTPUTS_DIR = BASE_DIR / "outputs" / "comics"
AI_WATERMARK_TEXT = "AI辅助生成"

_BATCH_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{4,64}$")
_FILENAME_RE = re.compile(r"^[a-zA-Z0-9_.-]+\.png$")

_GPT_IMAGE_SIZES = {"1024x1024", "1024x1536", "1536x1024", "auto"}
_GPT_IMAGE_QUALITIES = {"low", "medium", "high", "auto"}

_DALLE3_SIZE_MAP = {
    "1024x1024": "1024x1024",
    "1024x1536": "1024x1792",
    "1536x1024": "1792x1024",
    "1024x1792": "1024x1792",
    "1792x1024": "1792x1024",
    "auto": "1024x1024",
}

_DALLE3_QUALITY_MAP = {
    "high": "hd",
    "hd": "hd",
    "medium": "standard",
    "low": "standard",
    "auto": "standard",
    "standard": "standard",
}

_FONT_CANDIDATES = [
    "C:/Windows/Fonts/msyhbd.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "C:/Windows/Fonts/NotoSansSC-VF.ttf",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
]

ClientFactory = Callable[[ImageSettings], Any]


def _default_client_factory(settings: ImageSettings) -> AsyncOpenAI:
    return AsyncOpenAI(
        api_key=settings.api_key,
        base_url=settings.base_url,
        timeout=settings.timeout_seconds,
        max_retries=1,
    )


def sanitize_batch_id(raw: Optional[str]) -> str:
    """Validate client batch_id or create a safe random batch identifier."""
    candidate = (raw or "").strip()
    if candidate and _BATCH_ID_RE.match(candidate):
        return candidate
    return f"comic-{uuid4().hex[:12]}"


def resolve_output_file(batch_id: str, filename: str) -> Path:
    """Resolve a generated PNG output path while blocking path traversal."""
    if not _BATCH_ID_RE.match(batch_id or ""):
        raise ValueError("Invalid batch_id.")
    if not _FILENAME_RE.match(filename or ""):
        raise ValueError("Invalid filename.")
    root = OUTPUTS_DIR.resolve()
    target = (root / batch_id / filename).resolve()
    if target.parent.parent != root:
        raise ValueError("Output path escapes outputs directory.")
    return target


def _build_output_url(batch_id: str, filename: str) -> str:
    return f"/outputs/comics/{batch_id}/{filename}?v={int(time.time() * 1000)}"


def is_gpt_image(model: str) -> bool:
    """Return True when the model follows OpenAI GPT-Image parameter semantics."""
    return "gpt-image" in (model or "").lower()


def normalize_image_params(model: str, size: str, quality: str) -> tuple[str, str]:
    """Normalize size and quality parameters per OpenAI image model family."""
    clean_size = (size or "1024x1024").strip().lower()
    clean_quality = (quality or "medium").strip().lower()
    if is_gpt_image(model):
        norm_size = clean_size if clean_size in _GPT_IMAGE_SIZES else "1024x1024"
        norm_quality = clean_quality if clean_quality in _GPT_IMAGE_QUALITIES else "medium"
        return norm_size, norm_quality

    norm_size = _DALLE3_SIZE_MAP.get(clean_size, "1024x1024")
    norm_quality = _DALLE3_QUALITY_MAP.get(clean_quality, "standard")
    return norm_size, norm_quality


def build_panel_image_prompt(
    panel: StoryboardPanel,
    character_lock: list[CharacterVisualLock],
    visual_style: str,
    use_reference_image: bool = False,
) -> str:
    """Compose a character-consistent, text-free image generation prompt for one panel."""
    base_prompt = (panel.image_prompt or "").strip()
    parts: list[str] = []

    if use_reference_image:
        parts.append(
            "Using the attached Panel 1 reference image, strictly preserve the exact character facial features, "
            "hairstyles, outfits, color palette, and illustration style while rendering this new scene:"
        )

    if visual_style and visual_style not in base_prompt:
        parts.append(f"Art style: {visual_style}.")

    missing_anchors = [
        lock.fixed_prompt_anchor.strip()
        for lock in character_lock
        if lock.fixed_prompt_anchor and lock.fixed_prompt_anchor.strip() not in base_prompt
    ]
    if missing_anchors:
        parts.append("Character locks: " + "; ".join(missing_anchors) + ".")

    if base_prompt:
        parts.append(base_prompt)

    framing = ", ".join(filter(None, [panel.shot_type, panel.emotion, panel.action_description]))
    if framing and panel.action_description not in base_prompt:
        parts.append(f"Composition & action: {framing}.")

    if "no text" not in base_prompt.lower():
        parts.append("Strict constraint: no text, no speech bubbles, no captions, no watermark, no logos.")

    combined = " ".join(parts).strip()
    if len(combined) > 3800:
        combined = combined[:3797].rstrip() + "..."
    return combined


def _to_png_bytes(raw_bytes: bytes) -> bytes:
    """Validate and normalize image bytes into a standard PNG byte stream."""
    with Image.open(BytesIO(raw_bytes)) as img:
        rgb = img.convert("RGB")
        buf = BytesIO()
        rgb.save(buf, format="PNG")
        return buf.getvalue()


async def _extract_image_bytes(response: Any, timeout_seconds: float) -> tuple[bytes, Optional[str]]:
    """Extract PNG bytes and optional revised_prompt from an OpenAI ImagesResponse."""
    items = getattr(response, "data", None) or []
    if not items:
        raise LLMClientError("生图接口未返回任何图片数据。", status_code=502)

    first = items[0]
    revised_prompt = getattr(first, "revised_prompt", None)
    b64_data = getattr(first, "b64_json", None)
    if b64_data:
        raw = base64.b64decode(b64_data)
        return _to_png_bytes(raw), revised_prompt

    img_url = getattr(first, "url", None)
    if img_url:
        async with httpx.AsyncClient(timeout=timeout_seconds) as http_client:
            dl = await http_client.get(img_url)
            dl.raise_for_status()
            return _to_png_bytes(dl.content), revised_prompt

    raise LLMClientError("生图返回体既无 b64_json 也无图片 url。", status_code=502)


def _translate_image_error(exc: Exception, base_url: str, model: str) -> LLMClientError:
    """Map OpenAI image API exceptions into actionable user-facing LLMClientError."""
    if isinstance(exc, LLMClientError):
        return exc
    if isinstance(exc, APITimeoutError):
        return LLMClientError("生图请求超时，请稍后重试或调大超时配置。", status_code=504)
    if isinstance(exc, APIConnectionError):
        return LLMClientError(f"无法连接生图服务（{base_url}），请检查网络或代理设置。", status_code=502)
    if isinstance(exc, APIStatusError):
        msg = str(getattr(exc, "message", "") or exc)
        if exc.status_code == 401:
            return LLMClientError("生图 API Key 无效或已过期（HTTP 401），请检查配置。", status_code=400)
        if exc.status_code == 403:
            if "verif" in msg.lower():
                return LLMClientError(
                    f"OpenAI 组织尚未通过验证，无法调用 {model}（HTTP 403）。可先在设置中改用 gpt-image-1.5 / dall-e-3 或完成 OpenAI 组织认证。",
                    status_code=400,
                )
            return LLMClientError(f"生图接口无访问权限（HTTP 403）：{msg}", status_code=400)
        if exc.status_code == 429:
            return LLMClientError("生图接口配额不足或触发限流（HTTP 429），请检查账单或稍后再试。", status_code=429)
        if exc.status_code == 400:
            return LLMClientError(f"生图请求参数或内容被拒绝（HTTP 400）：{msg}", status_code=400)
        return LLMClientError(f"生图服务返回错误（HTTP {exc.status_code}）：{msg}", status_code=502)
    return LLMClientError(f"生图处理异常：{exc}", status_code=502)


async def _generate_with_fallback(
    client: Any,
    settings: ImageSettings,
    prompt: str,
    norm_size: str,
    norm_quality: str,
) -> Any:
    """Invoke images.generate with graceful removal of unsupported optional fields."""
    kwargs: dict[str, Any] = {
        "model": settings.model,
        "prompt": prompt,
        "n": 1,
        "size": norm_size,
        "quality": norm_quality,
    }
    if not is_gpt_image(settings.model):
        kwargs["response_format"] = "b64_json"

    try:
        return await client.images.generate(**kwargs)
    except BadRequestError as exc:
        err_lower = str(exc).lower()
        retried = False
        if "response_format" in err_lower and "response_format" in kwargs:
            kwargs.pop("response_format", None)
            retried = True
        if "quality" in err_lower and "quality" in kwargs:
            kwargs.pop("quality", None)
            retried = True
        if retried:
            return await client.images.generate(**kwargs)
        raise


async def _call_openai_image_api(
    client: Any,
    settings: ImageSettings,
    prompt: str,
    norm_size: str,
    norm_quality: str,
    ref_png_bytes: Optional[bytes],
    use_reference_consistency: bool,
    panel_index: int,
) -> tuple[bytes, Optional[str], str]:
    """Call OpenAI images.edit (for reference consistency) or images.generate with fallback."""
    consistency_mode = "anchor_panel" if panel_index == 1 else "prompt_anchor"

    if ref_png_bytes is not None and use_reference_consistency and is_gpt_image(settings.model):
        try:
            edit_resp = await client.images.edit(
                model=settings.model,
                image=("panel_1.png", ref_png_bytes, "image/png"),
                prompt=prompt,
                n=1,
                size=norm_size,
                quality=norm_quality,
            )
            png_bytes, revised = await _extract_image_bytes(edit_resp, settings.timeout_seconds)
            return png_bytes, revised, "reference_edit"
        except APIStatusError as exc:
            if exc.status_code not in (400, 404, 405, 422):
                raise
            consistency_mode = "prompt_anchor_fallback"

    gen_resp = await _generate_with_fallback(client, settings, prompt, norm_size, norm_quality)
    png_bytes, revised = await _extract_image_bytes(gen_resp, settings.timeout_seconds)
    return png_bytes, revised, consistency_mode


def _load_cjk_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in _FONT_CANDIDATES:
        path = Path(candidate)
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    cleaned = (text or "").strip()
    if not cleaned:
        return []
    lines: list[str] = []
    for paragraph in cleaned.splitlines():
        current = ""
        for ch in paragraph:
            trial = current + ch
            bbox = draw.textbbox((0, 0), trial, font=font)
            if (bbox[2] - bbox[0]) <= max_width or not current:
                current = trial
            else:
                lines.append(current)
                current = ch
        if current:
            lines.append(current)
    return lines


def apply_ai_watermark(png_bytes: bytes, label: str = AI_WATERMARK_TEXT) -> bytes:
    """Stamp an explicit semi-transparent AI disclosure pill in the top-right corner."""
    text = (label or AI_WATERMARK_TEXT).strip()
    if not text:
        return png_bytes
    with Image.open(BytesIO(png_bytes)) as src:
        base = src.convert("RGBA")
    width, height = base.size
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    font_size = max(12, min(22, round(width * 0.021)))
    font = _load_cjk_font(font_size)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = max(1, bbox[2] - bbox[0])
    text_h = max(1, bbox[3] - bbox[1])

    pad_x = max(6, round(font_size * 0.55))
    pad_y = max(3, round(font_size * 0.3))
    box_w = text_w + pad_x * 2
    box_h = text_h + pad_y * 2
    margin = max(6, round(width * 0.016))

    x1 = max(box_w + 2, width - margin)
    x0 = max(2, x1 - box_w)
    y0 = max(2, margin)
    y1 = min(height - 2, y0 + box_h)

    draw.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=max(4, (y1 - y0) // 2),
        fill=(20, 22, 28, 168),
    )
    text_x = x0 + max(1, (x1 - x0 - text_w) // 2) - bbox[0]
    text_y = y0 + max(1, (y1 - y0 - text_h) // 2) - bbox[1]
    draw.text((text_x, text_y), text, font=font, fill=(255, 255, 255, 236))

    composited = Image.alpha_composite(base, overlay).convert("RGB")
    buf = BytesIO()
    composited.save(buf, format="PNG")
    return buf.getvalue()


def stitch_comic_strip(
    panel_entries: list[tuple[StoryboardPanel, Path]],
    comic_title: str,
    output_path: Path,
    overlay_captions: bool = True,
) -> Path:
    """Stitch panel PNG files into a vertical editorial manga strip with Chinese dialogue bars."""
    content_width = 960
    outer_pad = 32
    border_px = 6
    gap_px = 28
    canvas_width = content_width + outer_pad * 2

    title_font = _load_cjk_font(34)
    badge_font = _load_cjk_font(22)
    caption_font = _load_cjk_font(26)

    dummy = Image.new("RGB", (canvas_width, 200), "#f3f4f7")
    dummy_draw = ImageDraw.Draw(dummy)

    prepared: list[dict[str, Any]] = []
    for panel, img_path in panel_entries:
        with Image.open(img_path) as src:
            rgb = src.convert("RGB")
            scaled_h = max(240, round(rgb.height * (content_width / rgb.width)))
            resized = rgb.resize((content_width, scaled_h), Image.Resampling.LANCZOS)

        caption_lines = (
            _wrap_text(dummy_draw, panel.dialogue_caption, caption_font, content_width - 48)
            if overlay_captions and panel.dialogue_caption.strip()
            else []
        )
        line_h = 36
        caption_h = (len(caption_lines) * line_h + 32) if caption_lines else 0
        prepared.append(
            {
                "panel": panel,
                "image": resized,
                "caption_lines": caption_lines,
                "caption_h": caption_h,
                "line_h": line_h,
            }
        )

    header_h = 92
    total_height = outer_pad + header_h
    for entry in prepared:
        total_height += border_px * 2 + entry["image"].height + entry["caption_h"] + gap_px
    total_height += outer_pad - gap_px

    canvas = Image.new("RGB", (canvas_width, max(total_height, 300)), "#f3f4f7")
    draw = ImageDraw.Draw(canvas)

    # Header banner
    title_text = (comic_title or "漫画分镜长图").strip()
    draw.text((outer_pad, outer_pad + 6), title_text, font=title_font, fill="#14161c")
    subtitle_text = f"共 {len(prepared)} 格 · 番茄小说 CRM 分镜成图拼版 · {AI_WATERMARK_TEXT}"
    draw.text((outer_pad, outer_pad + 52), subtitle_text, font=badge_font, fill="#636877")

    cursor_y = outer_pad + header_h
    for entry in prepared:
        panel: StoryboardPanel = entry["panel"]
        panel_img: Image.Image = entry["image"]
        caption_h: int = entry["caption_h"]
        frame_total_h = panel_img.height + caption_h + border_px * 2

        # Outer ink manga border
        draw.rectangle(
            [
                outer_pad - border_px,
                cursor_y,
                outer_pad + content_width + border_px,
                cursor_y + frame_total_h,
            ],
            fill="#14161c",
        )

        # Panel artwork
        canvas.paste(panel_img, (outer_pad, cursor_y + border_px))

        # Panel index badge in top-left corner
        badge_label = f"{panel.panel_index:02d}"
        draw.rounded_rectangle(
            [outer_pad + 14, cursor_y + border_px + 14, outer_pad + 72, cursor_y + border_px + 50],
            radius=8,
            fill="#14161c",
        )
        draw.text((outer_pad + 27, cursor_y + border_px + 19), badge_label, font=badge_font, fill="#ffffff")

        # Bottom Chinese caption bar
        if caption_h > 0:
            cap_top = cursor_y + border_px + panel_img.height
            draw.rectangle(
                [outer_pad, cap_top, outer_pad + content_width, cap_top + caption_h],
                fill="#14161c",
            )
            text_y = cap_top + 16
            for line in entry["caption_lines"]:
                draw.text((outer_pad + 24, text_y), line, font=caption_font, fill="#ffffff")
                text_y += entry["line_h"]

        cursor_y += frame_total_h + gap_px

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_path, format="PNG")
    return output_path


def _parse_dimensions(size: str) -> tuple[int, int]:
    if size == "1024x1536":
        return (768, 1152)
    if size == "1536x1024":
        return (1152, 768)
    return (1024, 768)


def _render_demo_panel_png(
    panel: StoryboardPanel,
    visual_style: str,
    dimensions: tuple[int, int],
) -> bytes:
    """Synthesize a crisp editorial storyboard card PNG for offline demo mode."""
    width, height = dimensions
    palettes = [
        ("#1a2038", "#3a4d8f", "#f2a81d"),
        ("#2a1624", "#7a2e4d", "#f5b8c8"),
        ("#122629", "#28656e", "#74d4d0"),
        ("#241b16", "#6b432c", "#f3b165"),
    ]
    bg_dark, bg_mid, accent = palettes[(panel.panel_index - 1) % len(palettes)]

    img = Image.new("RGB", (width, height), bg_dark)
    draw = ImageDraw.Draw(img)

    # Diagonal editorial comic bands & subtle halftone dots
    draw.polygon([(0, 0), (width, 0), (width, int(height * 0.45)), (0, int(height * 0.65))], fill=bg_mid)
    for gx in range(28, width, 36):
        for gy in range(28, height, 36):
            draw.ellipse([gx, gy, gx + 3, gy + 3], fill="#ffffff")

    # Dark semi-opaque card center for crisp readable scene beats
    card_margin_x = 56
    card_margin_y = int(height * 0.17)
    draw.rounded_rectangle(
        [card_margin_x, card_margin_y, width - card_margin_x, height - card_margin_y],
        radius=20,
        fill="#14161c",
        outline=accent,
        width=4,
    )

    f_num = _load_cjk_font(44)
    f_title = _load_cjk_font(32)
    f_meta = _load_cjk_font(22)
    f_body = _load_cjk_font(24)

    # Header tags inside card
    draw.text((card_margin_x + 32, card_margin_y + 26), f"PANEL {panel.panel_index:02d}", font=f_num, fill=accent)
    draw.text((card_margin_x + 32, card_margin_y + 84), f"{visual_style} · {panel.shot_type} · {panel.emotion}", font=f_meta, fill="#b9bfd0")

    title_lines = _wrap_text(draw, panel.title, f_title, width - (card_margin_x + 32) * 2)[:2]
    ty = card_margin_y + 132
    for line in title_lines:
        draw.text((card_margin_x + 32, ty), line, font=f_title, fill="#ffffff")
        ty += 42

    action_lines = _wrap_text(draw, panel.action_description, f_body, width - (card_margin_x + 32) * 2)[:5]
    ay = ty + 18
    for line in action_lines:
        draw.text((card_margin_x + 32, ay), line, font=f_body, fill="#dde1ec")
        ay += 34

    draw.text((card_margin_x + 32, height - card_margin_y - 44), "离线分镜预览图 · 配置 OpenAI Key 后生成真实 AI 漫画", font=f_meta, fill="#8b92a6")

    buf = BytesIO()
    img.save(buf, format="PNG")
    return apply_ai_watermark(buf.getvalue())


def _render_and_save_demo_panel(
    panel: StoryboardPanel,
    batch_id: str,
    panel_path: Path,
    visual_style: str,
    dims: tuple[int, int],
) -> StoryboardPanel:
    """Render and persist one demo preview PNG and update its Phase2ImageSlot."""
    clone = panel.model_copy(deep=True)
    png_bytes = _render_demo_panel_png(clone, visual_style, dims)
    panel_path.write_bytes(png_bytes)
    clone.phase2_spec = Phase2ImageSlot(
        status="generated",
        reference_panel_index=None if clone.panel_index == 1 else 1,
        image_url=_build_output_url(batch_id, panel_path.name),
        overlay_text=clone.dialogue_caption,
        revised_prompt=None,
        consistency_mode="offline_preview",
        error=None,
    )
    return clone


def generate_demo_comic_images(req: GenerateComicImagesRequest) -> GenerateComicImagesResponse:
    """Generate local Pillow preview panels and stitched strip without calling external OpenAI APIs."""
    batch_id = sanitize_batch_id(req.batch_id)
    batch_dir = OUTPUTS_DIR / batch_id
    batch_dir.mkdir(parents=True, exist_ok=True)

    target_set = (
        {idx for idx in req.target_panel_indices}
        if req.target_panel_indices
        else {p.panel_index for p in req.panels}
    )
    size_str = req.image_override.size if req.image_override and req.image_override.size else "1024x1024"
    dims = _parse_dimensions(size_str)

    updated_panels: list[StoryboardPanel] = []
    strip_entries: list[tuple[StoryboardPanel, Path]] = []

    for panel in sorted(req.panels, key=lambda p: p.panel_index):
        clone = panel.model_copy(deep=True)
        panel_path = resolve_output_file(batch_id, f"panel_{clone.panel_index}.png")

        if clone.panel_index in target_set or not panel_path.exists():
            clone = _render_and_save_demo_panel(clone, batch_id, panel_path, req.visual_style, dims)
        else:
            if not clone.phase2_spec.image_url:
                clone.phase2_spec.image_url = _build_output_url(batch_id, panel_path.name)
            clone.phase2_spec.status = "generated"

        strip_entries.append((clone, panel_path))
        updated_panels.append(clone)

    stitched_url: Optional[str] = None
    if req.stitch_strip and strip_entries:
        strip_path = resolve_output_file(batch_id, "strip.png")
        stitch_comic_strip(
            strip_entries,
            comic_title=req.comic_title,
            output_path=strip_path,
            overlay_captions=req.overlay_captions,
        )
        stitched_url = _build_output_url(batch_id, "strip.png")

    return GenerateComicImagesResponse(
        mode="mock_preview",
        model_used="offline-preview-renderer",
        size_used=f"{dims[0]}x{dims[1]}",
        quality_used="preview",
        batch_id=batch_id,
        consistency_used="offline_preview",
        panels=updated_panels,
        stitched_image_url=stitched_url,
        succeeded_count=len(updated_panels),
        failed_count=0,
    )


async def iter_demo_comic_images(req: GenerateComicImagesRequest) -> AsyncIterator[dict[str, Any]]:
    """Stream offline demo panel rendering events progressively."""
    batch_id = sanitize_batch_id(req.batch_id)
    batch_dir = OUTPUTS_DIR / batch_id
    batch_dir.mkdir(parents=True, exist_ok=True)

    sorted_panels = sorted(req.panels, key=lambda p: p.panel_index)
    target_set = (
        {idx for idx in req.target_panel_indices}
        if req.target_panel_indices
        else {p.panel_index for p in sorted_panels}
    )
    size_str = req.image_override.size if req.image_override and req.image_override.size else "1024x1024"
    dims = _parse_dimensions(size_str)
    panel1_first = bool(req.use_reference_consistency and 1 in target_set and len(target_set) > 1)

    yield {
        "type": "batch_started",
        "batch_id": batch_id,
        "target_panel_indices": sorted(target_set),
        "panel1_first": panel1_first,
        "model": "offline-preview-renderer",
        "size": f"{dims[0]}x{dims[1]}",
        "quality": "preview",
    }

    results_by_idx: dict[int, StoryboardPanel] = {}
    panel_paths: dict[int, Path] = {}
    done_count = 0
    total_targets = len(target_set)

    async def _render_one(panel: StoryboardPanel) -> tuple[StoryboardPanel, Path]:
        out_path = resolve_output_file(batch_id, f"panel_{panel.panel_index}.png")
        rendered = await asyncio.to_thread(
            _render_and_save_demo_panel,
            panel,
            batch_id,
            out_path,
            req.visual_style,
            dims,
        )
        return rendered, out_path

    if panel1_first:
        panel1_obj = next((p for p in sorted_panels if p.panel_index == 1), None)
        if panel1_obj is not None:
            yield {"type": "panel_started", "panel_indices": [1], "stage": "anchor"}
            rendered_1, path_1 = await _render_one(panel1_obj)
            results_by_idx[1] = rendered_1
            panel_paths[1] = path_1
            done_count += 1
            yield {
                "type": "panel_done",
                "panel": rendered_1.model_dump(),
                "completed_count": done_count,
                "total_count": total_targets,
            }
        concurrent_targets = [p for p in sorted_panels if p.panel_index in target_set and p.panel_index != 1]
    else:
        concurrent_targets = [p for p in sorted_panels if p.panel_index in target_set]

    if concurrent_targets:
        yield {
            "type": "panel_started",
            "panel_indices": [p.panel_index for p in concurrent_targets],
            "stage": "concurrent",
        }
        tasks = [asyncio.create_task(_render_one(p)) for p in concurrent_targets]
        try:
            for finished in asyncio.as_completed(tasks):
                rendered, out_path = await finished
                results_by_idx[rendered.panel_index] = rendered
                panel_paths[rendered.panel_index] = out_path
                done_count += 1
                yield {
                    "type": "panel_done",
                    "panel": rendered.model_dump(),
                    "completed_count": done_count,
                    "total_count": total_targets,
                }
        finally:
            for t in tasks:
                if not t.done():
                    t.cancel()

    final_panels: list[StoryboardPanel] = []
    strip_entries: list[tuple[StoryboardPanel, Path]] = []
    for panel in sorted_panels:
        if panel.panel_index in results_by_idx:
            current = results_by_idx[panel.panel_index]
        else:
            current = panel.model_copy(deep=True)
            existing_path = resolve_output_file(batch_id, f"panel_{current.panel_index}.png")
            if existing_path.exists():
                panel_paths[current.panel_index] = existing_path
                if not current.phase2_spec.image_url:
                    current.phase2_spec.image_url = _build_output_url(batch_id, existing_path.name)
                current.phase2_spec.status = "generated"
        if current.panel_index in panel_paths:
            strip_entries.append((current, panel_paths[current.panel_index]))
        final_panels.append(current)

    stitched_url: Optional[str] = None
    if req.stitch_strip and strip_entries:
        yield {"type": "stitching", "batch_id": batch_id}
        strip_path = resolve_output_file(batch_id, "strip.png")
        await asyncio.to_thread(
            stitch_comic_strip,
            strip_entries,
            req.comic_title,
            strip_path,
            req.overlay_captions,
        )
        stitched_url = _build_output_url(batch_id, "strip.png")

    resp = GenerateComicImagesResponse(
        mode="mock_preview",
        model_used="offline-preview-renderer",
        size_used=f"{dims[0]}x{dims[1]}",
        quality_used="preview",
        batch_id=batch_id,
        consistency_used="offline_preview",
        panels=final_panels,
        stitched_image_url=stitched_url,
        succeeded_count=len(final_panels),
        failed_count=0,
    )
    yield {"type": "completed", "result": resp.model_dump()}


async def iter_generate_comic_images(
    req: GenerateComicImagesRequest,
    settings: ImageSettings,
    client_factory: Optional[ClientFactory] = None,
) -> AsyncIterator[dict[str, Any]]:
    """Stream OpenAI image rendering progress per panel, then stitch vertical comic strip."""
    if not settings.is_configured:
        raise MissingAPIKeyError(
            "未检测到有效的生图 API Key。请在右上角“设置 -> 生图模型”填写 Key，或在 .env 中配置 IMAGE_API_KEY。"
        )

    batch_id = sanitize_batch_id(req.batch_id)
    batch_dir = OUTPUTS_DIR / batch_id
    batch_dir.mkdir(parents=True, exist_ok=True)

    sorted_panels = sorted(req.panels, key=lambda p: p.panel_index)
    target_set = (
        {idx for idx in req.target_panel_indices}
        if req.target_panel_indices
        else {p.panel_index for p in sorted_panels}
    )

    norm_size, norm_quality = normalize_image_params(settings.model, settings.size, settings.quality)
    factory = client_factory or _default_client_factory
    client = factory(settings)

    use_ref_flow = bool(req.use_reference_consistency and is_gpt_image(settings.model))
    need_panel1_first = bool(use_ref_flow and 1 in target_set and len(target_set) > 1)

    try:
        results_by_idx: dict[int, StoryboardPanel] = {}
        panel_paths: dict[int, Path] = {}
        ref_png_bytes: Optional[bytes] = None
        consistency_modes: list[str] = []
        first_fatal_error: Optional[LLMClientError] = None
        done_count = 0
        total_targets = len(target_set)

        # Pre-load Panel 1 reference bytes when redrawing panels 2..N without regenerating Panel 1
        panel1_path = resolve_output_file(batch_id, "panel_1.png")
        if use_ref_flow and 1 not in target_set and panel1_path.exists():
            ref_png_bytes = panel1_path.read_bytes()

        yield {
            "type": "batch_started",
            "batch_id": batch_id,
            "target_panel_indices": sorted(target_set),
            "panel1_first": need_panel1_first,
            "model": settings.model,
            "size": norm_size,
            "quality": norm_quality,
        }

        async def _render_single(
            panel: StoryboardPanel,
            ref_bytes: Optional[bytes],
        ) -> tuple[StoryboardPanel, Optional[Path], Optional[bytes], Optional[LLMClientError]]:
            clone = panel.model_copy(deep=True)
            use_ref = bool(ref_bytes is not None and req.use_reference_consistency and clone.panel_index != 1)
            prompt = build_panel_image_prompt(
                clone,
                req.character_lock,
                req.visual_style,
                use_reference_image=use_ref,
            )
            try:
                png_bytes, revised_prompt, mode = await _call_openai_image_api(
                    client=client,
                    settings=settings,
                    prompt=prompt,
                    norm_size=norm_size,
                    norm_quality=norm_quality,
                    ref_png_bytes=ref_bytes,
                    use_reference_consistency=req.use_reference_consistency,
                    panel_index=clone.panel_index,
                )
                out_path = resolve_output_file(batch_id, f"panel_{clone.panel_index}.png")
                out_path.write_bytes(apply_ai_watermark(png_bytes))
                clone.phase2_spec = Phase2ImageSlot(
                    status="generated",
                    reference_panel_index=None if clone.panel_index == 1 else 1,
                    image_url=_build_output_url(batch_id, out_path.name),
                    overlay_text=clone.dialogue_caption,
                    revised_prompt=revised_prompt,
                    consistency_mode=mode,
                    error=None,
                )
                return clone, out_path, png_bytes, None
            except Exception as exc:
                err = _translate_image_error(exc, settings.base_url, settings.model)
                clone.phase2_spec = Phase2ImageSlot(
                    status="failed",
                    reference_panel_index=None if clone.panel_index == 1 else 1,
                    image_url=None,
                    overlay_text=clone.dialogue_caption,
                    revised_prompt=None,
                    consistency_mode=None,
                    error=err.message,
                )
                return clone, None, None, err

        # Step 1: Render Panel 1 first only when reference-consistency flow needs it
        if need_panel1_first:
            panel1_obj = next((p for p in sorted_panels if p.panel_index == 1), None)
            if panel1_obj is not None:
                yield {"type": "panel_started", "panel_indices": [1], "stage": "anchor"}
                rendered_1, path_1, bytes_1, err_1 = await _render_single(panel1_obj, None)
                results_by_idx[1] = rendered_1
                done_count += 1
                if path_1 is not None and bytes_1 is not None:
                    panel_paths[1] = path_1
                    ref_png_bytes = bytes_1
                    if rendered_1.phase2_spec.consistency_mode:
                        consistency_modes.append(rendered_1.phase2_spec.consistency_mode)
                    yield {
                        "type": "panel_done",
                        "panel": rendered_1.model_dump(),
                        "completed_count": done_count,
                        "total_count": total_targets,
                    }
                elif err_1 is not None:
                    first_fatal_error = err_1
                    if err_1.status_code in (400, 401, 403, 429, 502, 504):
                        raise err_1
                    yield {
                        "type": "panel_failed",
                        "panel": rendered_1.model_dump(),
                        "error": err_1.message,
                        "completed_count": done_count,
                        "total_count": total_targets,
                    }
            concurrent_targets = [
                p for p in sorted_panels if p.panel_index in target_set and p.panel_index != 1
            ]
        else:
            concurrent_targets = [p for p in sorted_panels if p.panel_index in target_set]

        # Step 2: Render concurrent targets and yield each panel immediately via as_completed
        if concurrent_targets:
            semaphore = asyncio.Semaphore(5)

            async def _render_bounded(panel: StoryboardPanel):
                async with semaphore:
                    return await _render_single(panel, ref_png_bytes)

            yield {
                "type": "panel_started",
                "panel_indices": [p.panel_index for p in concurrent_targets],
                "stage": "concurrent",
            }
            tasks = [asyncio.create_task(_render_bounded(p)) for p in concurrent_targets]
            try:
                for finished in asyncio.as_completed(tasks):
                    rendered, path_obj, _, err_obj = await finished
                    results_by_idx[rendered.panel_index] = rendered
                    done_count += 1
                    if path_obj is not None:
                        panel_paths[rendered.panel_index] = path_obj
                        if rendered.phase2_spec.consistency_mode:
                            consistency_modes.append(rendered.phase2_spec.consistency_mode)
                        yield {
                            "type": "panel_done",
                            "panel": rendered.model_dump(),
                            "completed_count": done_count,
                            "total_count": total_targets,
                        }
                    else:
                        if err_obj is not None and first_fatal_error is None:
                            first_fatal_error = err_obj
                        yield {
                            "type": "panel_failed",
                            "panel": rendered.model_dump(),
                            "error": err_obj.message if err_obj else "生图失败",
                            "completed_count": done_count,
                            "total_count": total_targets,
                        }
            finally:
                for t in tasks:
                    if not t.done():
                        t.cancel()

        # Step 3: Preserve non-targeted panels and collect any existing PNGs on disk for stitching
        final_panels: list[StoryboardPanel] = []
        succeeded = 0
        failed = 0
        strip_entries: list[tuple[StoryboardPanel, Path]] = []

        for panel in sorted_panels:
            if panel.panel_index in results_by_idx:
                current = results_by_idx[panel.panel_index]
            else:
                current = panel.model_copy(deep=True)
                existing_path = resolve_output_file(batch_id, f"panel_{current.panel_index}.png")
                if existing_path.exists():
                    panel_paths[current.panel_index] = existing_path
                    if not current.phase2_spec.image_url:
                        current.phase2_spec.image_url = _build_output_url(batch_id, existing_path.name)
                    current.phase2_spec.status = "generated"

            if current.phase2_spec.status == "generated" and current.panel_index in panel_paths:
                succeeded += 1
                strip_entries.append((current, panel_paths[current.panel_index]))
            elif current.phase2_spec.status == "failed":
                failed += 1

            final_panels.append(current)

        if succeeded == 0 and first_fatal_error is not None:
            raise first_fatal_error

        stitched_url: Optional[str] = None
        if req.stitch_strip and strip_entries:
            yield {"type": "stitching", "batch_id": batch_id}
            strip_path = resolve_output_file(batch_id, "strip.png")
            await asyncio.to_thread(
                stitch_comic_strip,
                strip_entries,
                req.comic_title,
                strip_path,
                req.overlay_captions,
            )
            stitched_url = _build_output_url(batch_id, "strip.png")

        if "reference_edit" in consistency_modes:
            summary_consistency = "reference_edit"
        elif "prompt_anchor_fallback" in consistency_modes:
            summary_consistency = "prompt_anchor_fallback"
        elif consistency_modes:
            summary_consistency = consistency_modes[-1]
        else:
            summary_consistency = "prompt_anchor"

        response = GenerateComicImagesResponse(
            mode="live",
            model_used=settings.model,
            size_used=norm_size,
            quality_used=norm_quality,
            batch_id=batch_id,
            consistency_used=summary_consistency,
            panels=final_panels,
            stitched_image_url=stitched_url,
            succeeded_count=succeeded,
            failed_count=failed,
        )
        yield {"type": "completed", "result": response.model_dump()}
    finally:
        await _close_client(client)


async def generate_comic_images(
    req: GenerateComicImagesRequest,
    settings: ImageSettings,
    client_factory: Optional[ClientFactory] = None,
) -> GenerateComicImagesResponse:
    """Render storyboard panels via OpenAI Images API with Panel-1 consistency and strip stitching."""
    final_result: Optional[dict[str, Any]] = None
    async for event in iter_generate_comic_images(req, settings, client_factory=client_factory):
        if event.get("type") == "completed":
            final_result = event["result"]
    if final_result is None:
        raise LLMClientError("生图流程未返回完整结果。", status_code=502)
    return GenerateComicImagesResponse.model_validate(final_result)

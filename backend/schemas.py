"""Pydantic schemas for Stage 1 analysis and Stage 2 dual-track generation."""

from __future__ import annotations

from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field

from backend.crm_rules import CRMStage


class LLMOverride(BaseModel):
    """Optional per-request LLM endpoint override (never persisted on server)."""

    base_url: Optional[str] = None
    api_key: Optional[str] = None
    model: Optional[str] = None


class ImageOverride(BaseModel):
    """Optional per-request Phase 2 image API override (never persisted on server)."""

    base_url: Optional[str] = None
    api_key: Optional[str] = None
    model: Optional[str] = None
    size: Optional[str] = None
    quality: Optional[str] = None


class NovelInputRequest(BaseModel):
    """Input payload for Stage 1 novel understanding and hook planning."""

    novel_text: str = Field(..., min_length=50, max_length=30000)
    novel_title: Optional[str] = Field(default=None, max_length=120)
    genre: Optional[str] = Field(default=None, max_length=60)
    target_audience: str = Field(default="18-30 女性", max_length=60)
    crm_stage: CRMStage = Field(default="acquisition")
    crm_sub_scenario: Optional[str] = Field(default=None, max_length=60)
    visual_style: str = Field(default="自动匹配", max_length=60)
    panel_count: int = Field(default=4, ge=3, le=6)
    content_format: Optional[str] = Field(default=None, max_length=60)
    offer_incentive: str = Field(default="无福利", max_length=120)
    llm_override: Optional[LLMOverride] = None


class CharacterProfile(BaseModel):
    """Structured character extracted from the novel excerpt."""

    name: str
    role: str = Field(..., description="主角 / 反派 / 关键配角")
    traits: str
    relationship: str


class ClimaxCandidate(BaseModel):
    """Ranked plot climax or hook candidate extracted from source text."""

    id: str
    title: str
    category: str = Field(..., description="信息差 / 打脸爽点 / 情绪峰值 / 悬念反转")
    score: int = Field(..., ge=1, le=100)
    source_quote: str
    reason: str
    recommended_for_stage: bool = True


class HookPlan(BaseModel):
    """Three-beat CRM-tailored hook plan for operator selection and editing."""

    id: str
    name: str
    angle: str
    opening_hook: str
    escalation: str
    cliffhanger: str
    why_fit_crm: str
    selected_climax_ids: List[str] = Field(default_factory=list)


class AnalyzeResponse(BaseModel):
    """Output of Stage 1: human-in-the-loop confirmation gate payload."""

    mode: Literal["live", "mock_preview"] = "live"
    model_used: str
    crm_stage: CRMStage
    inferred_title: str
    inferred_genre: str = Field(default="综合题材", max_length=60)
    suggested_visual_style: str = Field(default="全彩条漫", max_length=60)
    chapter_summary: str
    core_conflict: str
    characters: List[CharacterProfile] = Field(..., min_length=1)
    climaxes: List[ClimaxCandidate] = Field(..., min_length=1)
    hook_plans: List[HookPlan] = Field(..., min_length=1)


class CharacterVisualLock(BaseModel):
    """Locked character appearance spec shared across all comic panels and Phase 2."""

    character_name: str
    role: str
    appearance: str
    outfit: str
    hairstyle_accessories: str
    color_palette: str
    fixed_prompt_anchor: str


class Phase2ImageSlot(BaseModel):
    """Interface contract for Phase 2 image generation and stitching."""

    status: Literal["ready_for_phase2", "generated", "failed"] = "ready_for_phase2"
    reference_panel_index: Optional[int] = None
    image_url: Optional[str] = None
    overlay_text: str
    revised_prompt: Optional[str] = None
    consistency_mode: Optional[str] = None
    error: Optional[str] = None


class StoryboardPanel(BaseModel):
    """Single comic panel specification and Phase 2 generation prompt."""

    panel_index: int = Field(..., ge=1)
    title: str
    hook_role: str
    shot_type: str
    emotion: str
    action_description: str
    dialogue_caption: str
    image_prompt: str
    negative_prompt: str
    phase2_spec: Phase2ImageSlot


class GenerateComicRequest(BaseModel):
    """Input payload for Track A comic storyboard generation (or single-panel rewrite)."""

    novel_text: str = Field(..., min_length=50, max_length=30000)
    novel_title: str = Field(..., min_length=1, max_length=120)
    genre: str = Field(default="综合题材", max_length=60)
    target_audience: str
    crm_stage: CRMStage
    crm_sub_scenario: Optional[str] = Field(default=None, max_length=60)
    visual_style: str = Field(default="全彩条漫", max_length=60)
    panel_count: int = Field(default=4, ge=3, le=6)
    content_format: Optional[str] = Field(default=None, max_length=60)
    chapter_summary: Optional[str] = Field(default=None, max_length=500)
    characters: List[CharacterProfile]
    selected_hook: HookPlan
    selected_climaxes: List[ClimaxCandidate]
    single_panel_index: Optional[int] = Field(default=None, ge=1, le=6)
    existing_character_lock: Optional[List[CharacterVisualLock]] = None
    existing_panels: Optional[List[StoryboardPanel]] = None
    llm_override: Optional[LLMOverride] = None


class GenerateComicResponse(BaseModel):
    """Output of Track A: character visual locks, storyboard panels, and Phase 2 contract."""

    mode: Literal["live", "mock_preview"] = "live"
    model_used: str
    comic_title: str
    story_arc_summary: str
    consistency_strategy: str
    character_lock: List[CharacterVisualLock] = Field(..., min_length=1)
    panels: List[StoryboardPanel] = Field(..., min_length=1)


class ComplianceReport(BaseModel):
    """Deterministic post-generation validation report for a channel copy item."""

    passed: bool
    char_counts: Dict[str, int] = Field(default_factory=dict)
    warnings: List[str] = Field(default_factory=list)


class VideoSegment(BaseModel):
    """Single timeline beat for short-video comic drama linked to a storyboard panel."""

    panel_index: int = Field(..., ge=1)
    time_range: str
    camera_audio: str
    screen_text: str
    voiceover: str


class ChannelCopyItem(BaseModel):
    """Structured copy output for one CRM distribution channel."""

    channel_id: str
    channel_name: str
    format_label: str = ""
    media_type: str = "text"
    title: str
    body: str
    hashtags: List[str] = Field(default_factory=list)
    cta: str
    extra_fields: Dict[str, str] = Field(default_factory=dict)
    video_segments: List[VideoSegment] = Field(default_factory=list)
    compliance: Optional[ComplianceReport] = None


class GenerateCopyRequest(BaseModel):
    """Input payload for Track B CRM multi-channel copy generation."""

    novel_text: str = Field(..., min_length=50, max_length=30000)
    novel_title: str = Field(..., min_length=1, max_length=120)
    genre: str = Field(default="综合题材", max_length=60)
    target_audience: str
    crm_stage: CRMStage
    crm_sub_scenario: Optional[str] = Field(default=None, max_length=60)
    channels: List[str] = Field(default_factory=list)
    panel_count: int = Field(default=4, ge=3, le=6)
    content_format: Optional[str] = Field(default=None, max_length=60)
    core_conflict: str
    selected_hook: HookPlan
    selected_climaxes: List[ClimaxCandidate]
    storyboard_panels: Optional[List[StoryboardPanel]] = None
    offer_incentive: str = Field(default="无福利", max_length=120)
    llm_override: Optional[LLMOverride] = None


class GenerateCopyResponse(BaseModel):
    """Output of Track B: stage-aligned copy across selected CRM channels."""

    mode: Literal["live", "mock_preview"] = "live"
    model_used: str
    crm_stage: CRMStage
    stage_label: str
    strategy_rationale: str
    cta_framework: List[str] = Field(default_factory=list)
    channel_copies: List[ChannelCopyItem] = Field(..., min_length=1)


class ConfigTestRequest(BaseModel):
    """Connectivity check request for an OpenAI-compatible model endpoint."""

    llm_override: Optional[LLMOverride] = None


class ImageConfigTestRequest(BaseModel):
    """Connectivity check request for the reserved Phase 2 image generation endpoint."""

    image_override: Optional[ImageOverride] = None


class GenerateComicImagesRequest(BaseModel):
    """Phase 2 payload contract for batch or single-panel storyboard illustration rendering."""

    panels: List[StoryboardPanel] = Field(..., min_length=1)
    character_lock: List[CharacterVisualLock] = Field(default_factory=list)
    visual_style: str = Field(default="全彩条漫", max_length=60)
    comic_title: str = Field(default="漫画分镜", max_length=120)
    batch_id: Optional[str] = Field(default=None, max_length=64)
    target_panel_indices: Optional[List[int]] = Field(default=None)
    use_reference_consistency: bool = Field(default=True)
    stitch_strip: bool = Field(default=True)
    overlay_captions: bool = Field(default=True)
    image_override: Optional[ImageOverride] = None


class GenerateComicImagesResponse(BaseModel):
    """Output of Phase 2 batch or single-panel comic image generation."""

    mode: Literal["live", "mock_preview"] = "live"
    model_used: str
    size_used: str
    quality_used: str
    batch_id: str
    consistency_used: str
    panels: List[StoryboardPanel]
    stitched_image_url: Optional[str] = None
    succeeded_count: int
    failed_count: int


class AnalyzeLLMOutput(BaseModel):
    """Structured JSON contract expected from the LLM in Stage 1."""

    inferred_title: str
    inferred_genre: str = Field(default="综合题材", max_length=60)
    suggested_visual_style: str = Field(default="全彩条漫", max_length=60)
    chapter_summary: str
    core_conflict: str
    characters: List[CharacterProfile] = Field(..., min_length=1)
    climaxes: List[ClimaxCandidate] = Field(..., min_length=1)
    hook_plans: List[HookPlan] = Field(..., min_length=1)


class PanelLLMOutput(BaseModel):
    """Structured JSON contract expected from the LLM per storyboard panel."""

    panel_index: int = Field(..., ge=1)
    title: str
    hook_role: str
    shot_type: str
    emotion: str
    action_description: str
    dialogue_caption: str
    image_prompt: str
    negative_prompt: str = "text, watermark, speech bubble, logo, signature, blurry, extra limbs, deformed hands"


class ComicLLMOutput(BaseModel):
    """Structured JSON contract expected from the LLM in Track A."""

    comic_title: str
    story_arc_summary: str
    consistency_strategy: str
    character_lock: List[CharacterVisualLock] = Field(..., min_length=1)
    panels: List[PanelLLMOutput] = Field(..., min_length=1)


class ChannelCopyLLMOutput(BaseModel):
    """Structured JSON contract expected from the LLM per CRM channel."""

    channel_id: str
    channel_name: Optional[str] = None
    title: str
    body: str = ""
    hashtags: List[str] = Field(default_factory=list)
    cta: str
    extra_fields: Dict[str, str] = Field(default_factory=dict)
    video_segments: List[VideoSegment] = Field(default_factory=list)


class CopyLLMOutput(BaseModel):
    """Structured JSON contract expected from the LLM in Track B."""

    strategy_rationale: str
    cta_framework: List[str] = Field(default_factory=list)
    channel_copies: List[ChannelCopyLLMOutput] = Field(..., min_length=1)


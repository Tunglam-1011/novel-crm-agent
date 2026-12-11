"""Generate the self-contained GitHub Pages static bundle in docs/."""

from __future__ import annotations

import base64
import json
from pathlib import Path
import shutil
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.crm_rules import (  # noqa: E402
    AUDIENCE_PROFILES,
    CHANNEL_SPECS,
    CRM_STAGES,
    FORBIDDEN_AD_WORDS,
    OFFER_PRESETS,
    UNAUTHORIZED_OFFER_WORDS,
    VISUAL_STYLES,
    list_sub_scenarios_for_stage,
)
from backend.sample_data import (  # noqa: E402
    SAMPLE_NOVELS,
    build_mock_analysis,
    build_mock_comic,
    build_mock_copy,
)
from backend.schemas import (  # noqa: E402
    GenerateComicRequest,
    GenerateCopyRequest,
    NovelInputRequest,
)

FRONTEND_DIR = ROOT_DIR / "frontend"
DOCS_DIR = ROOT_DIR / "docs"


def build_static_payload() -> dict:
    """Build complete pre-rendered metadata and sample outputs for static GitHub Pages hosting."""
    metadata = {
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

    analyses: dict = {}
    comics: dict = {}
    copies: dict = {}

    for sample in SAMPLE_NOVELS:
        sid = sample["id"]
        analyses[sid] = {}
        comics[sid] = {}
        copies[sid] = {}

        for stage_id in CRM_STAGES:
            analyze_req = NovelInputRequest(
                novel_text=sample["text"],
                novel_title=sample["title"],
                genre=None,
                target_audience=sample["target_audience"],
                crm_stage=stage_id,
                visual_style=sample["visual_style"],
                panel_count=4,
                offer_incentive="无福利",
            )
            analysis = build_mock_analysis(analyze_req)
            analyses[sid][stage_id] = analysis.model_dump()

        base_analysis = analyses[sid]["acquisition"]
        for panel_count in (3, 4, 5):
            comic_req = GenerateComicRequest(
                novel_text=sample["text"],
                novel_title=base_analysis["inferred_title"],
                genre=base_analysis["inferred_genre"],
                target_audience=sample["target_audience"],
                crm_stage="acquisition",
                visual_style=base_analysis["suggested_visual_style"],
                panel_count=panel_count,
                characters=base_analysis["characters"],
                selected_hook=base_analysis["hook_plans"][0],
                selected_climaxes=base_analysis["climaxes"][:2],
            )
            comics[sid][str(panel_count)] = build_mock_comic(comic_req).model_dump()

        default_panels = comics[sid]["4"]["panels"]
        for stage_id in CRM_STAGES:
            stage_analysis = analyses[sid][stage_id]
            copies[sid][stage_id] = {}
            for offer_key, offer_val in (("none", "无福利"), ("with_offer", "前几章限免")):
                copy_req = GenerateCopyRequest(
                    novel_text=sample["text"],
                    novel_title=stage_analysis["inferred_title"],
                    genre=stage_analysis["inferred_genre"],
                    target_audience=sample["target_audience"],
                    crm_stage=stage_id,
                    channels=[],
                    panel_count=4,
                    core_conflict=stage_analysis["core_conflict"],
                    selected_hook=stage_analysis["hook_plans"][0],
                    selected_climaxes=stage_analysis["climaxes"][:2],
                    storyboard_panels=default_panels,
                    offer_incentive=offer_val,
                )
                copies[sid][stage_id][offer_key] = build_mock_copy(copy_req).model_dump()

    return {
        "metadata": metadata,
        "analyses": analyses,
        "comics": comics,
        "copies": copies,
    }


def _inline_script_safe(js_code: str) -> str:
    """Prevent premature </script> closing when inlining JS into HTML."""
    return js_code.replace("</script>", "<\\/script>").replace("</SCRIPT>", "<\\/SCRIPT>")


def build_single_file_html(
    output_path: Path = DOCS_DIR / "share.html",
    payload: dict | None = None,
) -> Path:
    """Build a self-contained single HTML file that opens directly via file:// without a server."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if payload is None:
        payload = build_static_payload()

    static_data_js = (
        "window.__STATIC_SHARE_DATA__ = "
        + json.dumps(payload, ensure_ascii=False, indent=2)
        + ";"
    )
    css_text = (FRONTEND_DIR / "styles.css").read_text(encoding="utf-8")
    app_js = (FRONTEND_DIR / "app.js").read_text(encoding="utf-8")
    raw_html = (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")

    icon_path = FRONTEND_DIR / "tomato-icon.webp"
    icon_data_uri = ""
    if icon_path.exists():
        b64 = base64.b64encode(icon_path.read_bytes()).decode("ascii")
        icon_data_uri = f"data:image/webp;base64,{b64}"

    inline_js = "\n".join(
        [
            f"window.__STATIC_APP_ICON__ = {json.dumps(icon_data_uri)};",
            _inline_script_safe(static_data_js),
            _inline_script_safe(app_js),
        ]
    )

    html = (
        raw_html.replace('<link rel="stylesheet" href="/static/styles.css" />', f"<style>\n{css_text}\n</style>")
        .replace('href="/static/tomato-icon.webp"', f'href="{icon_data_uri}"')
        .replace('src="/static/tomato-icon.webp"', f'src="{icon_data_uri}"')
        .replace('<script src="/static/app.js"></script>', f"<script>\n{inline_js}\n</script>")
    )
    output_path.write_text(html, encoding="utf-8")
    return output_path


def build_pages(output_dir: Path = DOCS_DIR) -> Path:
    """Write static site assets into output_dir for GitHub Pages and single-file share.html."""
    output_dir.mkdir(parents=True, exist_ok=True)

    payload = build_static_payload()
    static_data_js = (
        "/* Auto-generated by scripts/build_pages.py for GitHub Pages static hosting */\n"
        "window.__STATIC_SHARE_DATA__ = "
        + json.dumps(payload, ensure_ascii=False, indent=2)
        + ";\n"
    )
    (output_dir / "static_data.js").write_text(static_data_js, encoding="utf-8")

    shutil.copy2(FRONTEND_DIR / "styles.css", output_dir / "styles.css")
    shutil.copy2(FRONTEND_DIR / "app.js", output_dir / "app.js")
    icon_src = FRONTEND_DIR / "tomato-icon.webp"
    if icon_src.exists():
        shutil.copy2(icon_src, output_dir / "tomato-icon.webp")

    raw_html = (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")
    static_html = (
        raw_html.replace('href="/static/styles.css"', 'href="./styles.css"')
        .replace('href="/static/tomato-icon.webp"', 'href="./tomato-icon.webp"')
        .replace('src="/static/tomato-icon.webp"', 'src="./tomato-icon.webp"')
        .replace(
            '<script src="/static/app.js"></script>',
            '<script src="./static_data.js"></script>\n  <script src="./app.js"></script>',
        )
    )
    (output_dir / "index.html").write_text(static_html, encoding="utf-8")
    (output_dir / ".nojekyll").write_text("", encoding="utf-8")
    build_single_file_html(output_dir / "share.html", payload=payload)
    return output_dir


if __name__ == "__main__":
    dest = build_pages()
    print(f"Built GitHub Pages bundle at: {dest}")

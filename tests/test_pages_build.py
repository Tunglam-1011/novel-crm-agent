"""Tests verifying the GitHub Pages static bundle generator and output files."""

import json
from pathlib import Path

from scripts.build_pages import build_pages


def test_build_pages_creates_self_contained_static_bundle(tmp_path: Path):
    out = build_pages(tmp_path)

    expected_files = {"index.html", "share.html", "styles.css", "app.js", "static_data.js", "tomato-icon.webp", ".nojekyll"}
    assert expected_files.issubset({p.name for p in out.iterdir()})

    share_html = (out / "share.html").read_text(encoding="utf-8")
    share_head = share_html.split("</head>")[0]
    assert 'href="/static/' not in share_head
    assert 'src="/static/' not in share_head
    assert '<link rel="stylesheet"' not in share_head
    assert 'href="./tomato-icon.webp"' not in share_head
    assert 'src="./tomato-icon.webp"' not in share_head
    assert "<style>" in share_html
    assert "window.__STATIC_SHARE_DATA__" in share_html
    assert "data:image/webp;base64," in share_html

    html = (out / "index.html").read_text(encoding="utf-8")
    assert "/static/" not in html
    assert "古言 · 重生复仇" not in html
    assert "./tomato-icon.webp" in html
    assert "./styles.css" in html
    assert "./static_data.js" in html
    assert "./app.js" in html

    data_js = (out / "static_data.js").read_text(encoding="utf-8")
    prefix = "window.__STATIC_SHARE_DATA__ = "
    idx = data_js.find(prefix)
    assert idx != -1
    raw_json = data_js[idx + len(prefix) :].rstrip().rstrip(";")
    payload = json.loads(raw_json)

    assert len(payload["metadata"]["sample_novels"]) == 3
    assert len(payload["metadata"]["channels"]) == 8
    assert all(ch.get("format_label") and ch.get("media_type") for ch in payload["metadata"]["channels"])
    assert "自动匹配" in payload["metadata"]["visual_styles"]
    assert len(payload["metadata"]["offer_presets"]) == 4
    for sample in payload["metadata"]["sample_novels"]:
        sid = sample["id"]
        assert set(payload["analyses"][sid].keys()) == {"acquisition", "recall", "conversion"}
        assert set(payload["copies"][sid].keys()) == {"acquisition", "recall", "conversion"}
        for stage in ("acquisition", "recall", "conversion"):
            assert set(payload["copies"][sid][stage].keys()) == {"none", "with_offer"}
        douyin_item = payload["copies"][sid]["acquisition"]["none"]["channel_copies"][0]
        assert douyin_item["channel_id"] == "douyin"
        assert len(douyin_item["video_segments"]) == 4
        assert set(payload["comics"][sid].keys()) == {"3", "4", "5"}

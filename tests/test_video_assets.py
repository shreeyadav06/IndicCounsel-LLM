"""Verification tests for Task 1: video metrics store, bundled fonts, GSAP, and privacy-cropped assets."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIDEO = ROOT / "video"


def test_metrics_json_verified_schema() -> None:
    metrics_path = VIDEO / "metrics.json"
    assert metrics_path.exists(), "video/metrics.json must be generated"
    data = json.loads(metrics_path.read_text(encoding="utf-8"))

    corpus = data["corpus"]
    assert corpus["pdfs"] == 37
    assert corpus["canonical_cutoffs"] == 30301
    assert corpus["cutoffs"] == 38151
    assert corpus["clean_rows"] == 26625
    assert corpus["blueprint_pass"] == "11000/11000"
    assert corpus["languages"] == 9
    assert corpus["kcet_colleges"] == 267
    assert corpus["comedk_colleges"] == 161

    adaption = data["adaption"]
    assert adaption["grade_a_run"] == "53e8805f"
    assert adaption["grade_a_score"] == 9.0
    assert adaption["sft_run"] == "d7264e8f"
    assert adaption["sft_win_rate"] == 73.96
    assert adaption["lora_run"] == "aa57627d"
    assert adaption["lora_win_rate"] == 71.04
    assert adaption["dpo_pairs"] == 12000

    ev = data["eval"]
    assert ev["base_closed_book"] == "0/25"
    assert ev["prelim_40_overall"] == "30/40"
    assert ev["prelim_40_pct"] == 75.0
    assert ev["bylaws"] == "10/10"
    assert ev["multilingual"] == "10/10"
    assert ev["quant"] == "10/10"
    assert ev["version_7_status"] in {"running", "completed"}


def test_local_vendor_and_fonts_exist() -> None:
    gsap = VIDEO / "assets" / "vendor" / "gsap.min.js"
    assert gsap.exists() and gsap.stat().st_size > 20_000

    required_fonts = [
        "EBGaramond-400.woff2",
        "EBGaramond-700.woff2",
        "Inter-400.woff2",
        "Inter-700.woff2",
        "JetBrainsMono-400.woff2",
        "JetBrainsMono-700.woff2",
        "NotoSansKannada.woff2",
        "NotoSansDevanagari.woff2",
    ]
    fonts_dir = VIDEO / "assets" / "fonts"
    for name in required_fonts:
        f = fonts_dir / name
        assert f.exists() and f.stat().st_size > 1_000, f"Missing or empty font: {f}"


def test_media_assets_and_privacy_exclusions() -> None:
    media = VIDEO / "assets" / "media"
    expected_media = [
        "SeatSathi_Landing_Page.png",
        "SeatSathi_Voice_Agent.png",
        "tc1_landing.png",
        "tc2_ui_results.png",
        "tc3_e141_ui.png",
        "tc4_ui_cards.png",
        "tc5_freeform_query.png",
        "tc6_voice_session.png",
        "pdf-mockup.svg",
        "adaption_evals_clean.jpg",
        "adaption_run_clean.png",
    ]
    for name in expected_media:
        p = media / name
        assert p.exists() and p.stat().st_size > 1_000, f"Missing asset: {p}"

    audio = VIDEO / "assets" / "audio"
    assert (audio / "bgm.mp3").exists()
    assert (audio / "sfx_whoosh.wav").exists()

    banned_substrings = ("f93972e4", "System_Flow_Visual", "Gemini_Showcase_Mockup")
    for file_path in VIDEO.rglob("*"):
        for banned in banned_substrings:
            assert banned not in file_path.name, f"Banned asset copied into video/: {file_path}"

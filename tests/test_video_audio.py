"""Verification tests for Task 3: Indian-English VO WAVs, stamp SFX, and timing manifests."""

from __future__ import annotations

import json
import wave
from pathlib import Path

AUDIO_DIR = Path(__file__).resolve().parents[1] / "video" / "assets" / "audio"


def _wav_duration(path: Path) -> float:
    assert path.exists() and path.stat().st_size > 1_000, f"Missing or tiny WAV: {path}"
    with wave.open(str(path), "rb") as wf:
        assert wf.getframerate() in (24000, 44100, 48000)
        assert wf.getnframes() > 0
        return wf.getnframes() / float(wf.getframerate())


def test_sfx_stamp_and_bgm_assets() -> None:
    stamp_dur = _wav_duration(AUDIO_DIR / "sfx_stamp.wav")
    assert 0.08 <= stamp_dur <= 0.60
    assert (AUDIO_DIR / "bgm.mp3").exists()
    assert (AUDIO_DIR / "sfx_whoosh.wav").exists()


def _check_manifest(name: str, expected_ids: list[str], min_total: float, max_total: float) -> None:
    manifest_path = AUDIO_DIR / name
    assert manifest_path.exists(), f"Missing timing manifest: {manifest_path}"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))

    scenes = data["scenes"]
    assert [s["id"] for s in scenes] == expected_ids

    cursor = 0.0
    for sc in scenes:
        assert abs(sc["start"] - cursor) < 1e-3, f"Non-monotonic start in {name}: {sc}"
        wav_path = AUDIO_DIR.parent.parent / sc["vo_src"]
        measured = _wav_duration(wav_path)
        assert abs(measured - sc["vo_duration"]) < 0.05
        assert sc["duration"] >= measured + 0.7, f"Scene {sc['id']} too short for VO: {sc['duration']} vs {measured}"
        cursor = round(cursor + sc["duration"], 3)

    assert abs(data["total_duration"] - cursor) < 1e-2
    assert min_total <= data["total_duration"] <= max_total, f"Unexpected total in {name}: {data['total_duration']}"

    captions = data["captions"]
    assert len(captions) >= len(expected_ids)
    prev_end = 0.0
    for cap in captions:
        assert cap["text"].strip()
        assert cap["end"] > cap["start"] >= prev_end - 1e-3
        prev_end = cap["end"]


def test_timing_95s_manifest_contract() -> None:
    _check_manifest(
        "timing_95s.json",
        [
            "scene-1-hook",
            "scene-2-corpus",
            "scene-3-adaption",
            "scene-4-seatsathi",
            "scene-5-duel",
            "scene-6-openhub",
            "scene-7-cta",
        ],
        min_total=80.0,
        max_total=108.0,
    )


def test_timing_22s_manifest_contract() -> None:
    _check_manifest(
        "timing_22s.json",
        [
            "scene-1-hook",
            "scene-4-seatsathi",
            "scene-5-duel",
            "scene-7-cta",
        ],
        min_total=18.0,
        max_total=26.0,
    )

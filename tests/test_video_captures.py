"""Verification tests for Task 2: Playwright captures and CFR h264 yuv420p screencast."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from PIL import Image

CAPTURES_DIR = Path(__file__).resolve().parents[1] / "video" / "assets" / "captures"


def test_seatsathi_live_mp4_stream_contract() -> None:
    mp4 = CAPTURES_DIR / "seatsathi_live.mp4"
    assert mp4.exists() and mp4.stat().st_size > 100_000, "seatsathi_live.mp4 missing or empty"

    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_streams",
            str(mp4),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    streams = json.loads(probe.stdout)["streams"]
    video_streams = [s for s in streams if s["codec_type"] == "video"]
    audio_streams = [s for s in streams if s["codec_type"] == "audio"]

    assert len(video_streams) == 1
    assert len(audio_streams) == 0, "Track 3 video must be silent (no audio stream)"

    vs = video_streams[0]
    assert vs["codec_name"] == "h264"
    assert vs["pix_fmt"] == "yuv420p"
    assert vs["r_frame_rate"] == "30/1"
    assert int(vs.get("nb_frames", 0)) >= 300

    # Assert frame at t=0.5s is hydrated UI, not a blank white pre-load screen
    probe_frame = subprocess.run(
        ["ffmpeg", "-y", "-ss", "0.5", "-i", str(mp4), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
        capture_output=True,
        check=True,
    )
    import io

    with Image.open(io.BytesIO(probe_frame.stdout)) as im:
        rgb = im.convert("RGB")
        px = list(rgb.getdata())[::100]
        mean_luma = sum(0.299 * r + 0.587 * g + 0.114 * b for r, g, b in px) / len(px)
        assert mean_luma < 200, f"Leading frame looks blank/white (mean_luma={mean_luma:.1f})"


def test_open_hub_screenshots_resolution_and_integrity() -> None:
    expected = ("hf_lora.png", "hf_data.png", "kaggle_eval.png", "kaggle_dataset.png", "github_repo.png")
    for name in expected:
        p = CAPTURES_DIR / name
        assert p.exists() and p.stat().st_size > 20_000, f"Missing capture screenshot: {p}"
        with Image.open(p) as im:
            w, h = im.size
            assert w >= 1280 and h >= 720, f"Screenshot too small: {name} ({w}x{h})"

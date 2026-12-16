"""Capture live SeatSathi walkthrough video (CFR 30fps h264 yuv420p) and open-hub screenshots."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

SEATSATHI_URL = "https://seat-sathi.vercel.app/"

HUB_TARGETS = {
    "hf_lora.png": "https://huggingface.co/shreeyadav06/IndicCounsel-Gemma4-31B-LoRA",
    "hf_data.png": "https://huggingface.co/datasets/shreeyadav06/IndicCounsel-Data",
    "kaggle_eval.png": "https://www.kaggle.com/code/shreehehe/indiccounsel-bench-250-gemma4-31b-lora-eval",
    "kaggle_dataset.png": "https://www.kaggle.com/datasets/shreehehe/indiccounsel-data-and-indiccounsel-bench-250",
    "github_repo.png": "https://github.com/shreeyadav06/IndicCounsel-LLM",
}


def _smooth_scroll(page: Page, target_y: int, steps: int = 12, delay_ms: int = 90) -> None:
    cur_y = page.evaluate("window.scrollY")
    delta = (target_y - cur_y) / max(1, steps)
    for i in range(1, steps + 1):
        page.evaluate(f"window.scrollTo(0, {int(cur_y + delta * i)})")
        page.wait_for_timeout(delay_ms)


def capture_seatsathi_video(out_mp4: Path) -> Path:
    """Record public SeatSathi landing + feature cards + rank-predictor, then transcode CFR 30fps silent H.264."""
    tmp_dir = Path(tempfile.mkdtemp(prefix="seatsathi_rec_"))
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={"width": 1280, "height": 720},
                record_video_dir=str(tmp_dir),
                record_video_size={"width": 1280, "height": 720},
            )
            t0 = time.monotonic()
            page = context.new_page()
            page.goto(SEATSATHI_URL, wait_until="domcontentloaded", timeout=45_000)
            page.locator("h1").first.wait_for(state="visible", timeout=30_000)
            page.wait_for_timeout(1200)
            trim_start = max(0.0, time.monotonic() - t0 - 0.3)

            # Hover flip cards on LandingPage
            cards = page.locator("div[class*='cursor-pointer'], button, a")
            for idx in range(min(4, cards.count())):
                try:
                    cards.nth(idx).hover(timeout=800)
                    page.wait_for_timeout(500)
                except Exception:
                    pass

            _smooth_scroll(page, 620, steps=16, delay_ms=110)
            page.wait_for_timeout(2200)
            _smooth_scroll(page, 1180, steps=14, delay_ms=110)
            page.wait_for_timeout(2000)
            _smooth_scroll(page, 0, steps=12, delay_ms=90)
            page.wait_for_timeout(1000)

            # Navigate SPA cleanly via button click to /rank-predictor (avoids white cold-load flash)
            try:
                rp_btn = page.locator("a:has-text('Rank Predictor'), button:has-text('Rank Predictor')").first
                if rp_btn.count() > 0:
                    rp_btn.click(timeout=3000)
                    page.wait_for_timeout(1800)
                    rank_input = page.locator("input[type='number'], input[placeholder*='rank' i], input").first
                    if rank_input.count() > 0:
                        rank_input.click(timeout=2000)
                        rank_input.fill("12500", timeout=2000)
                        page.wait_for_timeout(900)
                        submit_btn = page.locator("button:has-text('Predict'), button:has-text('Find'), button[type='submit']").first
                        if submit_btn.count() > 0:
                            submit_btn.click(timeout=2000)
                            page.wait_for_timeout(2500)
            except Exception:
                pass

            _smooth_scroll(page, 420, steps=12, delay_ms=120)
            page.wait_for_timeout(4000)

            video = page.video
            context.close()
            browser.close()
            raw_webm = Path(video.path()) if video else next(tmp_dir.glob("*.webm"))

        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        # Trim initial page hydration delay and re-encode CFR 30fps silent H.264 yuv420p >= 22s
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-ss",
                f"{trim_start:.2f}",
                "-i",
                str(raw_webm),
                "-vf",
                "fps=30,scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=#0B0F17,tpad=stop_mode=clone:stop_duration=15",
                "-t",
                "22",
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "16",
                "-pix_fmt",
                "yuv420p",
                "-an",
                "-movflags",
                "+faststart",
                str(out_mp4),
            ],
            check=True,
            capture_output=True,
        )
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    return out_mp4


def capture_hub_screenshots(out_dir: Path) -> list[Path]:
    """Capture 1440x900 public screenshots of Hugging Face, Kaggle, and GitHub pages."""
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        for fname, url in HUB_TARGETS.items():
            dest = out_dir / fname
            page.goto(url, wait_until="domcontentloaded", timeout=45_000)
            try:
                page.wait_for_load_state("networkidle", timeout=15_000)
            except Exception:
                pass
            page.wait_for_timeout(2000)
            page.screenshot(path=str(dest), full_page=False)
            saved.append(dest)
        context.close()
        browser.close()
    return saved


def capture_all(out_dir: Path | None = None) -> list[Path]:
    repo_root = Path(__file__).resolve().parents[2]
    out_dir = out_dir or (repo_root / "video" / "assets" / "captures")
    mp4 = capture_seatsathi_video(out_dir / "seatsathi_live.mp4")
    shots = capture_hub_screenshots(out_dir)
    return [mp4, *shots]


if __name__ == "__main__":
    import sys

    if "--video-only" in sys.argv:
        repo_root = Path(__file__).resolve().parents[2]
        out_mp4 = repo_root / "video" / "assets" / "captures" / "seatsathi_live.mp4"
        capture_seatsathi_video(out_mp4)
        print(f"Captured video-only: {out_mp4} ({out_mp4.stat().st_size // 1024} KB)")
    else:
        results = capture_all()
        for p in results:
            print(f"Captured: {p} ({p.stat().st_size // 1024} KB)")

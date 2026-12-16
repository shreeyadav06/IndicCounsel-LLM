"""Harvest local GSAP, bundled fonts, SeatSathi UI assets, audio beds, and clean Adaption shots."""

from __future__ import annotations

import os
import re
import shutil
import urllib.request
from pathlib import Path
from PIL import Image


def _find_hyperframes_root() -> Path | None:
    local_app = Path(os.environ.get("LOCALAPPDATA", ""))
    npx_dir = local_app / "npm-cache" / "_npx"
    if npx_dir.exists():
        for cand in npx_dir.glob("*/node_modules/hyperframes"):
            if (cand / "dist").exists():
                return cand
    return None


def _download_indic_font(family_query: str, comment_tag: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 1_000:
        return
    url = f"https://fonts.googleapis.com/css2?family={family_query}&display=swap"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"
        },
    )
    css = urllib.request.urlopen(req, timeout=15).read().decode("utf-8")
    # Pick the script-specific @font-face block (e.g. /* kannada */ or /* devanagari */)
    m = re.search(rf"/\*\s*{comment_tag}\s*\*/.*?url\((https://[^)]+\.woff2)\)", css, re.S | re.I)
    if not m:
        urls = re.findall(r"url\((https://[^)]+\.woff2)\)", css)
        if not urls:
            raise RuntimeError(f"Could not resolve woff2 URL for {family_query}")
        font_url = urls[0]
    else:
        font_url = m.group(1)

    req_font = urllib.request.Request(font_url, headers={"User-Agent": "Mozilla/5.0"})
    dest.write_bytes(urllib.request.urlopen(req_font, timeout=15).read())


def _copy_if_exists(src: Path, dst: Path) -> Path:
    if not src.exists():
        raise FileNotFoundError(f"Expected source asset not found: {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return dst


def main(repo_root: Path | None = None) -> dict[str, Path]:
    repo_root = repo_root or Path(__file__).resolve().parents[2]
    video_dir = repo_root / "video"
    vendor_dir = video_dir / "assets" / "vendor"
    fonts_dir = video_dir / "assets" / "fonts"
    media_dir = video_dir / "assets" / "media"
    audio_dir = video_dir / "assets" / "audio"

    for d in (vendor_dir, fonts_dir, media_dir, audio_dir):
        d.mkdir(parents=True, exist_ok=True)

    outputs: dict[str, Path] = {}

    hf_root = _find_hyperframes_root()
    if not hf_root:
        raise RuntimeError("Could not locate cached hyperframes package in LOCALAPPDATA/npm-cache/_npx")

    # 1. Local GSAP vendor bundle
    gsap_src = hf_root / "dist" / "vendor" / "npm" / "gsap@3.14.2" / "dist" / "gsap.min.js"
    if not gsap_src.exists():
        gsap_src = next(hf_root.glob("dist/vendor/npm/gsap@*/dist/gsap.min.js"))
    outputs["gsap"] = _copy_if_exists(gsap_src, vendor_dir / "gsap.min.js")

    # 2. Bundled HyperFrames code-editorial fonts + local Indic woff2 subsets
    hf_fonts = hf_root / "dist" / "skills" / "hyperframes" / "assets" / "frame-presets" / "code-editorial" / "fonts"
    for fname in (
        "EBGaramond-400.woff2",
        "EBGaramond-700.woff2",
        "Inter-400.woff2",
        "Inter-700.woff2",
        "JetBrainsMono-400.woff2",
        "JetBrainsMono-700.woff2",
    ):
        outputs[fname] = _copy_if_exists(hf_fonts / fname, fonts_dir / fname)

    _download_indic_font("Noto+Sans+Kannada:wght@600;700", "kannada", fonts_dir / "NotoSansKannada.woff2")
    _download_indic_font("Noto+Sans+Devanagari:wght@600;700", "devanagari", fonts_dir / "NotoSansDevanagari.woff2")
    outputs["NotoSansKannada.woff2"] = fonts_dir / "NotoSansKannada.woff2"
    outputs["NotoSansDevanagari.woff2"] = fonts_dir / "NotoSansDevanagari.woff2"

    # 3. Crisp verified SeatSathi screenshots & pdf mockup (excluding Gemini-labeled JPG mockups)
    ss_root = repo_root.parent / "seatsathi github upload"
    outputs["SeatSathi_Landing_Page.png"] = _copy_if_exists(
        ss_root / "SeatSathi_Landing_Page.png", media_dir / "SeatSathi_Landing_Page.png"
    )
    outputs["SeatSathi_Voice_Agent.png"] = _copy_if_exists(
        ss_root / "SeatSathi_Voice_Agent.png", media_dir / "SeatSathi_Voice_Agent.png"
    )
    for tc in (
        "tc1_landing.png",
        "tc2_ui_results.png",
        "tc3_e141_ui.png",
        "tc4_ui_cards.png",
        "tc5_freeform_query.png",
        "tc6_voice_session.png",
    ):
        outputs[tc] = _copy_if_exists(ss_root / "tests" / "test-results" / tc, media_dir / tc)

    outputs["pdf-mockup.svg"] = _copy_if_exists(
        ss_root / "brag-output" / "composition" / "assets" / "pdf-mockup.svg",
        media_dir / "pdf-mockup.svg",
    )

    # 4. Audio beds & transition SFX (loop 60s BGM seamlessly to ~102s so 95s video never truncates)
    import subprocess

    bgm_src = ss_root / "brag-output" / "composition" / "assets" / "music" / "happy-beats-business-moves-vol-10-by-ende-dot-app.mp3"
    bgm_dst = audio_dir / "bgm.mp3"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-stream_loop",
            "2",
            "-i",
            str(bgm_src),
            "-t",
            "102",
            "-af",
            "volume=-17dB",
            "-c:a",
            "libmp3lame",
            "-q:a",
            "2",
            str(bgm_dst),
        ],
        check=True,
        capture_output=True,
    )
    outputs["bgm.mp3"] = bgm_dst
    outputs["sfx_whoosh.wav"] = _copy_if_exists(
        repo_root.parent / "clipping" / "assets" / "sounds" / "whoosh.wav",
        audio_dir / "sfx_whoosh.wav",
    )

    # 5. Clean privacy-safe Adaption dashboard captures from conversation artifacts
    art_dir = (
        Path(os.environ.get("USERPROFILE", ""))
        / ".gemini"
        / "antigravity"
        / "brain"
        / "0d486838-b817-437e-bbe3-da94919a0f9c"
        / ".user_uploaded"
    )
    evals_src = art_dir / "media_1797075755696_6c2a7187.jpg"
    run_src = art_dir / "media_1796796367027_b18fa3f1.png"

    with Image.open(evals_src) as im:
        w, h = im.size
        im.crop((2, 2, w - 2, h - 2)).convert("RGB").save(media_dir / "adaption_evals_clean.jpg", quality=95)
    outputs["adaption_evals_clean.jpg"] = media_dir / "adaption_evals_clean.jpg"

    with Image.open(run_src) as im:
        w, h = im.size
        im.crop((2, 2, w - 2, h - 2)).save(media_dir / "adaption_run_clean.png")
    outputs["adaption_run_clean.png"] = media_dir / "adaption_run_clean.png"

    return outputs


if __name__ == "__main__":
    harvested = main()
    print(f"Prepared {len(harvested)} video assets cleanly.")

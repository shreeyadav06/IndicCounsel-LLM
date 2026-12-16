"""Generate Indian-English neural VO clips, forensic stamp SFX, and word timing manifests."""

from __future__ import annotations

import asyncio
import json
import math
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any

import edge_tts

VOICE = "en-IN-NeerjaExpressiveNeural"
RATE = "+4%"

SCRIPT_95S: list[tuple[str, str, float]] = [
    (
        "scene-1-hook",
        "Indian college admissions run across three hundred page bulletins and strict bylaws. One wrong Choice Three answer permanently forfeits a student's allotted seat.",
        11.0,
    ),
    (
        "scene-2-corpus",
        "We forged IndicCounsel from thirty-seven official KCET, COMEDK, JoSAA, and NEET bulletins, enforcing zero-hallucination cutoff guardrails at a one hundred percent blueprint pass rate.",
        14.0,
    ),
    (
        "scene-3-adaption",
        "On Adaption Labs, we scaled twelve thousand contrastive DPO pairs and reasoning traces, reaching a Grade A nine point zero dataset and seventy-three point nine six percent win rate on Gemma Four thirty-one B.",
        15.0,
    ),
    (
        "scene-4-seatsathi",
        "In production on SeatSathi, client-side retrieval filters thirty-eight thousand one hundred fifty-one cutoffs locally while a Cloudflare Worker routes structured tool calls across nine Indian languages.",
        16.0,
    ),
    (
        "scene-5-duel",
        "Side by side against base Gemma Four, which scores zero out of twenty-five on closed-book cutoffs, IndicCounsel LoRA sweeps KEA bylaws ten out of ten and grounds every rank cleanly.",
        15.0,
    ),
    (
        "scene-6-openhub",
        "Every dataset, our two hundred fifty item held-out benchmark, and full four-bit LoRA weights are open-source and reproducible across Hugging Face, Kaggle, and GitHub.",
        12.0,
    ),
    (
        "scene-7-cta",
        "Try SeatSathi live today or reproduce every benchmark yourself on Kaggle.",
        7.0,
    ),
]

SCRIPT_22S: list[tuple[str, str, float]] = [
    (
        "scene-1-hook",
        "One Choice Three hallucination costs an Indian student their seat.",
        3.5,
    ),
    (
        "scene-4-seatsathi",
        "SeatSathi grounds thirty-eight thousand cutoffs across nine Indian languages.",
        5.5,
    ),
    (
        "scene-5-duel",
        "Base Gemma scores zero of twenty-five. IndicCounsel sweeps KEA bylaws ten of ten.",
        6.5,
    ),
    (
        "scene-7-cta",
        "Try SeatSathi live today on Hugging Face and Kaggle.",
        4.0,
    ),
]


def _synthesize_stamp_sfx(dest: Path) -> None:
    """Create crisp 220ms mechanical stamp thud + click at 48kHz mono PCM."""
    sr = 48000
    dur = 0.22
    n_samples = int(sr * dur)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dest), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(n_samples):
            t = i / sr
            # Initial click transient + damped 95Hz sub body
            click = math.sin(2 * math.pi * 1400 * t) * math.exp(-t * 95) * 0.45
            thud = math.sin(2 * math.pi * 95 * t) * math.exp(-t * 24) * 0.72
            val = max(-0.98, min(0.98, click + thud))
            frames.extend(struct.pack("<h", int(val * 32767)))
        wf.writeframes(bytes(frames))


async def _tts_clip_async(text: str, mp3_tmp: Path, rate: str = RATE) -> list[dict[str, Any]]:
    comm = edge_tts.Communicate(text, VOICE, rate=rate, boundary="WordBoundary")
    words: list[dict[str, Any]] = []
    with mp3_tmp.open("wb") as f:
        async for chunk in comm.stream():
            ctype = chunk.get("type")
            if ctype == "audio":
                f.write(chunk["data"])
            elif ctype == "WordBoundary":
                start_s = chunk["offset"] / 10_000_000.0
                dur_s = chunk["duration"] / 10_000_000.0
                words.append({"text": chunk["text"], "start": start_s, "end": start_s + dur_s})
    return words


def _transcode_vo_wav(src_mp3: Path, dst_wav: Path) -> float:
    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(src_mp3),
            "-af",
            "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-ar",
            "48000",
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            str(dst_wav),
        ],
        check=True,
        capture_output=True,
    )
    with wave.open(str(dst_wav), "rb") as wf:
        return round(wf.getnframes() / float(wf.getframerate()), 3)


def _chunk_captions(text: str, words: list[dict[str, Any]], scene_start: float, vo_dur: float) -> list[dict[str, Any]]:
    """Group word timestamps into clean 4-6 word caption phrases within scene window."""
    if not words:
        tokens = text.split()
        words = []
        step = vo_dur / max(1, len(tokens))
        for idx, tok in enumerate(tokens):
            words.append({"text": tok, "start": idx * step, "end": (idx + 1) * step})

    chunks: list[dict[str, Any]] = []
    group_size = 5
    for i in range(0, len(words), group_size):
        grp = words[i : i + group_size]
        phrase = " ".join(w["text"] for w in grp).strip()
        c_start = round(scene_start + 0.15 + grp[0]["start"], 3)
        c_end = round(scene_start + 0.15 + grp[-1]["end"], 3)
        if chunks and c_start < chunks[-1]["end"]:
            c_start = round(chunks[-1]["end"] + 0.02, 3)
        c_end = max(round(c_start + 0.35, 3), c_end)
        chunks.append({"start": c_start, "end": c_end, "text": phrase})
    return chunks


def _build_manifest(
    script: list[tuple[str, str, float]],
    sub_dir_name: str,
    prefix: str,
    audio_root: Path,
    rate: str = RATE,
) -> dict[str, Any]:
    scenes_meta: list[dict[str, Any]] = []
    all_captions: list[dict[str, Any]] = []
    cursor = 0.0

    with tempfile.TemporaryDirectory(prefix="edge_tts_") as tmp:
        tmp_dir = Path(tmp)
        for idx, (scene_id, spoken_text, min_dur) in enumerate(script, start=1):
            fname = f"{prefix}{idx}.wav"
            rel_vo = f"assets/audio/{sub_dir_name}/{fname}"
            dst_wav = audio_root / sub_dir_name / fname
            mp3_tmp = tmp_dir / f"{prefix}{idx}.mp3"

            words = asyncio.run(_tts_clip_async(spoken_text, mp3_tmp, rate=rate))
            vo_dur = _transcode_vo_wav(mp3_tmp, dst_wav)

            scene_dur = float(max(min_dur, round(math.ceil((vo_dur + 0.9) * 2) / 2, 1)))
            scene_captions = _chunk_captions(spoken_text, words, cursor, vo_dur)
            # Clamp final caption chunk strictly inside scene end
            for cap in scene_captions:
                cap["end"] = min(round(cursor + scene_dur - 0.15, 3), cap["end"])
                if cap["end"] <= cap["start"]:
                    cap["start"] = max(cursor, round(cap["end"] - 0.25, 3))
            all_captions.extend(scene_captions)

            scenes_meta.append(
                {
                    "id": scene_id,
                    "start": round(cursor, 3),
                    "duration": scene_dur,
                    "vo_src": rel_vo,
                    "vo_duration": vo_dur,
                }
            )
            cursor = round(cursor + scene_dur, 3)

    return {"total_duration": cursor, "scenes": scenes_meta, "captions": all_captions}


def main(audio_root: Path | None = None) -> tuple[dict[str, Any], dict[str, Any]]:
    repo_root = Path(__file__).resolve().parents[2]
    audio_root = audio_root or (repo_root / "video" / "assets" / "audio")
    _synthesize_stamp_sfx(audio_root / "sfx_stamp.wav")

    m95 = _build_manifest(SCRIPT_95S, "vo_95s", "s", audio_root)
    (audio_root / "timing_95s.json").write_text(json.dumps(m95, indent=2) + "\n", encoding="utf-8")

    m22 = _build_manifest(SCRIPT_22S, "vo_22s", "b", audio_root, rate="+12%")
    (audio_root / "timing_22s.json").write_text(json.dumps(m22, indent=2) + "\n", encoding="utf-8")
    return m95, m22


if __name__ == "__main__":
    m95, m22 = main()
    print(f"Generated 95s VO total={m95['total_duration']}s ({len(m95['captions'])} captions)")
    print(f"Generated 22s VO total={m22['total_duration']}s ({len(m22['captions'])} captions)")

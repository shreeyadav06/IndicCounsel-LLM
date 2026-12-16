"""Generate human-cadence VO clips using Curious Explainer's Kokoro-82M (am_michael) + studio mastering chain."""

from __future__ import annotations

import asyncio
import json
import math
import re
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf

KOKORO_VOICE = "bm_fable"
KOKORO_LANG = "en-gb"
SENTENCE_PAUSE_S = 0.24
CLAUSE_PAUSE_S = 0.11

STUDIO_VOCAL_CHAIN = (
    "highpass=f=85,"
    "equalizer=f=220:t=q:w=1.2:g=2.8,"
    "equalizer=f=3800:t=q:w=1.5:g=3.5,"
    "acompressor=threshold=-16dB:ratio=4:attack=5:release=50:makeup=2,"
    "loudnorm=I=-14:TP=-1.0:LRA=7"
)

SCRIPT_95S: list[tuple[str, str, float]] = [
    (
        "scene-1-hook",
        "Indian college admissions run across three hundred page bulletins, and strict bylaws. One wrong Choice Three answer permanently forfeits a student's allotted seat.",
        11.0,
    ),
    (
        "scene-2-corpus",
        "We forged IndicCounsel from thirty-seven official KCET, COMEDK, JoSAA, and NEET bulletins — enforcing zero-hallucination cutoff guardrails, at a one hundred percent blueprint pass rate.",
        14.0,
    ),
    (
        "scene-3-adaption",
        "On Adaption Labs, we scaled twelve thousand contrastive DPO pairs and reasoning traces — reaching a Grade A nine point zero dataset, and seventy-three point nine six percent win rate on Gemma Four thirty-one B.",
        15.0,
    ),
    (
        "scene-4-seatsathi",
        "In production on SeatSathi, client-side retrieval filters thirty-eight thousand one hundred fifty-one cutoffs locally — while a Cloudflare Worker routes structured tool calls across nine Indian languages.",
        16.0,
    ),
    (
        "scene-5-duel",
        "Side by side against base Gemma Four, which scores zero out of twenty-five on closed-book cutoffs — IndicCounsel LoRA sweeps KEA bylaws ten out of ten, and grounds every rank cleanly.",
        15.0,
    ),
    (
        "scene-6-openhub",
        "Every dataset, our two hundred fifty item held-out benchmark, and full four-bit LoRA weights — are open-source and reproducible across Hugging Face, Kaggle, and GitHub.",
        12.0,
    ),
    (
        "scene-7-cta",
        "Try SeatSathi live today — or reproduce every benchmark yourself on Kaggle.",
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
        "Base Gemma scores zero of twenty-five. IndicCounsel sweeps bylaws ten of ten.",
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
            click = math.sin(2 * math.pi * 1400 * t) * math.exp(-t * 95) * 0.45
            thud = math.sin(2 * math.pi * 95 * t) * math.exp(-t * 24) * 0.72
            val = max(-0.98, min(0.98, click + thud))
            frames.extend(struct.pack("<h", int(val * 32767)))
        wf.writeframes(bytes(frames))


def _split_clauses(text: str) -> list[tuple[str, float]]:
    """Split text into natural spoken clauses with human-like pause durations."""
    # Split on sentence enders (. ! ?) and clause breaks (— ;)
    parts = re.split(r"(?<=[.!?—])\s+", text.strip())
    clauses: list[tuple[str, float]] = []
    for idx, part in enumerate(parts):
        clean = part.replace("—", "").strip()
        if not clean:
            continue
        is_end = clean.endswith((".", "!", "?"))
        pause = SENTENCE_PAUSE_S if (is_end and idx < len(parts) - 1) else (CLAUSE_PAUSE_S if idx < len(parts) - 1 else 0.0)
        clauses.append((clean, pause))
    return clauses


def _find_kokoro_models(repo_root: Path) -> tuple[Path, Path] | None:
    yt_models = repo_root.parent / "YT automation" / "engine6_curious_explainer" / "models"
    onnx = yt_models / "kokoro-v1.0.onnx"
    voices = yt_models / "voices-v1.0.bin"
    if onnx.exists() and voices.exists():
        return onnx, voices
    return None


def _synthesize_kokoro_clip(
    kokoro: Any,
    text: str,
    dst_wav: Path,
    speed: float,
) -> tuple[float, list[dict[str, Any]]]:
    """Synthesize sentence/clause audio via Kokoro-82M, master with studio chain, return duration + word timings."""
    clauses = _split_clauses(text)
    audio_parts: list[np.ndarray] = []
    words: list[dict[str, Any]] = []
    t_cursor = 0.0
    sr = 24000

    for clause_text, pause_s in clauses:
        samples, sr = kokoro.create(clause_text, voice=KOKORO_VOICE, speed=speed, lang=KOKORO_LANG)
        clause_dur = len(samples) / float(sr)
        tokens = clause_text.split()
        if tokens:
            step = clause_dur / len(tokens)
            for idx, tok in enumerate(tokens):
                words.append(
                    {
                        "text": tok,
                        "start": round(t_cursor + idx * step, 3),
                        "end": round(t_cursor + (idx + 1) * step, 3),
                    }
                )
        audio_parts.append(samples)
        t_cursor += clause_dur
        if pause_s > 0:
            audio_parts.append(np.zeros(int(sr * pause_s), dtype=np.float32))
            t_cursor += pause_s

    full = np.concatenate(audio_parts)
    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        raw_path = Path(tf.name)
    try:
        sf.write(str(raw_path), full, sr)
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(raw_path),
                "-af",
                STUDIO_VOCAL_CHAIN,
                "-ar",
                "48000",
                "-ac",
                "1",
                "-c:a",
                "pcm_s16le",
                str(dst_wav),
            ],
            check=True,
        )
    finally:
        if raw_path.exists():
            raw_path.unlink()

    with wave.open(str(dst_wav), "rb") as wf:
        final_dur = round(wf.getnframes() / float(wf.getframerate()), 3)
    return final_dur, words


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
    kokoro: Any,
    script: list[tuple[str, str, float]],
    sub_dir_name: str,
    prefix: str,
    audio_root: Path,
    speed: float,
) -> dict[str, Any]:
    scenes_meta: list[dict[str, Any]] = []
    all_captions: list[dict[str, Any]] = []
    cursor = 0.0

    for idx, (scene_id, spoken_text, min_dur) in enumerate(script, start=1):
        fname = f"{prefix}{idx}.wav"
        rel_vo = f"assets/audio/{sub_dir_name}/{fname}"
        dst_wav = audio_root / sub_dir_name / fname

        vo_dur, words = _synthesize_kokoro_clip(kokoro, spoken_text, dst_wav, speed=speed)
        scene_dur = float(max(min_dur, round(math.ceil((vo_dur + 0.9) * 2) / 2, 1)))
        scene_captions = _chunk_captions(spoken_text, words, cursor, vo_dur)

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

    models = _find_kokoro_models(repo_root)
    if not models:
        raise FileNotFoundError("Curious Explainer Kokoro-82M models not found in ../YT automation/engine6_curious_explainer/models")

    from kokoro_onnx import Kokoro

    kokoro = Kokoro(str(models[0]), str(models[1]))

    m95 = _build_manifest(kokoro, SCRIPT_95S, "vo_95s", "s", audio_root, speed=1.02)
    (audio_root / "timing_95s.json").write_text(json.dumps(m95, indent=2) + "\n", encoding="utf-8")

    m22 = _build_manifest(kokoro, SCRIPT_22S, "vo_22s", "b", audio_root, speed=1.08)
    (audio_root / "timing_22s.json").write_text(json.dumps(m22, indent=2) + "\n", encoding="utf-8")
    return m95, m22


if __name__ == "__main__":
    m95, m22 = main()
    print(f"Generated Kokoro-82M ({KOKORO_VOICE}) 95s VO total={m95['total_duration']}s ({len(m95['captions'])} captions)")
    print(f"Generated Kokoro-82M ({KOKORO_VOICE}) 22s VO total={m22['total_duration']}s ({len(m22['captions'])} captions)")

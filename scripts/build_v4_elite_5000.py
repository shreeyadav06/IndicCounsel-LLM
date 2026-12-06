"""Build 5,000-row v4 Elite SFT seed (English + Hinglish, zero localization penalty) for adapt-sft + AutoScientist."""

import json
import os
import random
import sys

sys.path.insert(0, os.path.abspath("."))
from blueprint.policy_linter import BlueprintPolicyLinter

OUT_PATH = "data/forge/v4_elite_5000_sft.jsonl"
BENCH_PATH = "benchmarks/indic_counsel_bench_250.jsonl"
TARGET_ROWS = 5000


def _norm(text: str) -> str:
    return " ".join((text or "").strip().lower().split())


def _is_ascii_dominant(text: str) -> bool:
    if not text:
        return False
    ascii_chars = sum(1 for ch in text if ord(ch) < 128)
    return (ascii_chars / len(text)) >= 0.92


def _load_bench_prompts() -> set[str]:
    if not os.path.exists(BENCH_PATH):
        return set()
    with open(BENCH_PATH, "r", encoding="utf-8") as f:
        return {_norm(json.loads(l).get("prompt", "")) for l in f if l.strip()}


def _iter_source(path: str):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            yield json.loads(line)


def main():
    linter = BlueprintPolicyLinter()
    bench_prompts = _load_bench_prompts()
    seen = set()
    rows = []

    sources = [
        ("data/forge/v3_indic_counsel_sft_1500.jsonl", 0),
        ("data/forge/v3_reasoning_sft_2500.jsonl", 0),
        ("data/forge/v3_voice_9lang_3000.jsonl", 0),
        ("data/release/seatsathi_kcet_clean_multilingual.jsonl", 180),
    ]

    for src_path, min_words in sources:
        for rec in _iter_source(src_path):
            if len(rows) >= TARGET_ROWS:
                break
            instr = (rec.get("instruction") or rec.get("prompt") or "").strip()
            resp = (rec.get("response") or rec.get("completion") or "").strip()
            lang = (rec.get("language") or "en").lower()
            if not instr or not resp:
                continue
            if lang not in ("en", "hinglish", "") and not (_is_ascii_dominant(instr) and _is_ascii_dominant(resp)):
                continue
            if not (_is_ascii_dominant(instr) and _is_ascii_dominant(resp)):
                continue
            if min_words and len(resp.split()) < min_words:
                continue

            key = _norm(instr)
            if key in seen or key in bench_prompts:
                continue
            trace = (rec.get("reasoning_trace") or "").strip()
            enriched_resp = f"{resp}\n\n**Verification Trace:** {trace}" if trace else resp

            audit = linter.audit_record({"instruction": instr, "response": enriched_resp, "metadata": {}})
            if not audit.get("passed", False):
                continue

            seen.add(key)
            rows.append(
                {
                    "instruction": instr,
                    "response": enriched_resp,
                    "category": rec.get("category", "kcet_elite_v4"),
                    "language": "hinglish" if lang == "hinglish" else "en",
                }
            )
        if len(rows) >= TARGET_ROWS:
            break

    random.Random(2026120618).shuffle(rows)
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    size_mb = os.path.getsize(OUT_PATH) / (1024 * 1024)
    avg_w = sum(len(r["response"].split()) for r in rows) / max(1, len(rows))
    print(f"Built {len(rows)} rows -> {OUT_PATH} ({size_mb:.2f} MB), avg {avg_w:.1f} words/resp, 100% Blueprint pass, 0 bench overlap.")


if __name__ == "__main__":
    main()

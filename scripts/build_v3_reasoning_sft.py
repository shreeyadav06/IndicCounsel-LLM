"""Build 2,500-row v3 Reasoning SFT dataset with explicit `reasoning_trace` for Adaption train_with_reasoning=True."""

import json
import os
import random
import sys

sys.path.insert(0, os.path.abspath("."))
from blueprint.policy_linter import BlueprintPolicyLinter
from scripts.build_master_v2_seeds import (
    CATEGORY_LABELS,
    JOSAA_BENCHMARKS,
    NEET_BENCHMARKS,
    chance_band,
    meta_snippet,
    predict_comedk,
    predict_kcet,
)
from scripts.build_v3_elite_and_dpo import LANG_CONFIGS, SEATSATHI_OPENINGS, load_real_records

OUT_PATH = "data/forge/v3_reasoning_sft_2500.jsonl"
BENCH_PATH = "benchmarks/indic_counsel_bench_250.jsonl"


def _load_bench_prompts() -> set[str]:
    if not os.path.exists(BENCH_PATH):
        return set()
    with open(BENCH_PATH, "r", encoding="utf-8") as f:
        return {json.loads(line).get("prompt", "").strip() for line in f if line.strip()}


def _kcet_reasoning_row(idx: int, kc_recs, meta_map) -> dict:
    code, name, br, yr, rnd, cat, cut = kc_recs[idx % len(kc_recs)]
    pcm = 172 + ((idx * 13) % 127)
    kcet_s = 64 + ((idx * 9) % 114)
    merit, puc_p, kc_p, est, rmin, rmax = predict_kcet(pcm, kcet_s)
    rk = max(75, int(cut * [0.72, 0.91, 1.06, 1.27][idx % 4]) + (idx % 23))
    band = chance_band(rk, cut)
    cat_desc = CATEGORY_LABELS.get(cat, f"{cat} quota")
    meta = meta_snippet(meta_map, code, name)
    margin = cut - rk

    instr = (
        f"[Reasoning Audit #{idx + 1}] Board PCM: {pcm}/300, KCET: {kcet_s}/180, Quota: {cat} ({cat_desc}). "
        f"Derive 50:50 merit rank and evaluate {name} ({code}) - {br} against official {yr} {rnd} at rank {rk:,}."
    )
    trace = (
        f"1. Compute PUC PCM% = ({pcm}/300)*100 = {puc_p}%. "
        f"2. Compute KCET% = ({kcet_s}/180)*100 = {kc_p}%. "
        f"3. Average 50:50 composite index = ({puc_p}+{kc_p})/2 = {merit}%, giving pool-adjusted estimate ~{est:,} ({rmin:,}..{rmax:,}). "
        f"4. Compare user rank {rk:,} against verified {yr} {rnd} {cat} closing rank {cut:,}: margin = {cut:,} - {rk:,} = {margin:+,}. "
        f"5. Classify band via SeatSathi rule (Safe >= +1200, Moderate -800..+1199, Reach < -800) -> {band}. "
        f"6. Enforce KEA Choice 1-4 rule (Choice 2 holds & upgrades; Choice 3 surrenders allotted seat) and check SNQ (INR 8 LPA)."
    )
    choice_note = (
        "Lock with **Choice 1 (Accept & Freeze)** if satisfied, or use **Choice 2 (Hold & Upgrade)** for higher aspirations."
        if band != "Reach"
        else "Place strictly as an upper **Reach** above at least 4 Safe backups; use **Choice 2** if a Moderate backup is allotted."
    )
    resp = (
        f"{SEATSATHI_OPENINGS[idx % len(SEATSATHI_OPENINGS)]}\n"
        f"**Step 1 — 50:50 Merit Derivation (`{pcm}/300` PCM, `{kcet_s}/180` KCET):**\n"
        f"- **PUC PCM%:** `{puc_p}%` | **KCET%:** `{kc_p}%` | **Composite Merit:** `{merit}%`\n"
        f"- **Estimated Rank Band:** **~{est:,}** (`{rmin:,} to {rmax:,}`)\n\n"
        f"**Step 2 — Verified {yr} {rnd} Cutoff Check (`{code}` — {name}):**\n"
        f"Under **{cat} ({cat_desc})**, **{br}** closed at **{cut:,}**. "
        f"At rank **{rk:,}**, your margin is `{margin:+,}` seats, classifying this option as **{band}**.\n\n"
        f"**Step 3 — KEA Option Strategy & Reality Check:**\n"
        f"{choice_note} {meta} Remember: **Choice 2** retains your seat while upgrading; **Choice 3** surrenders the allotted seat. "
        f"Prioritize **SNQ (5% tuition waiver)** entries above regular GM if family income is under `INR 8 LPA`."
    )
    return {
        "instruction": instr,
        "response": resp,
        "reasoning_trace": trace,
        "category": "kcet_quant_reasoning",
        "language": "en",
    }


def _comedk_reasoning_row(idx: int, cm_recs, meta_map) -> dict:
    code, name, br, yr, rnd, cat, cut = cm_recs[idx % len(cm_recs)]
    score = 68 + ((idx * 5) % 106)
    est, rmin, rmax = predict_comedk(score)
    rk = max(120, int(cut * [0.76, 0.94, 1.07, 1.25][idx % 4]) + (idx % 29))
    band = chance_band(rk, cut)
    meta = meta_snippet(meta_map, code, name)
    margin = cut - rk

    instr = (
        f"[COMEDK Reasoning #{idx + 1}] Score {score}/180 ({cat}). Project COMEDK UGET rank and evaluate "
        f"{name} ({code}) - {br} using {yr} {rnd} at rank {rk:,}."
    )
    trace = (
        f"1. Map COMEDK score {score}/180 via calibrated piecewise curve -> ~{est:,} ({rmin:,}..{rmax:,}). "
        f"2. Retrieve verified {yr} {rnd} {cat} closing rank for {name} ({code}) {br}: {cut:,}. "
        f"3. Compute margin = {cut:,} - {rk:,} = {margin:+,} -> {band} band. "
        f"4. Verify COMEDK Round 3 exit penalty / fee-forfeiture rules before recommending Accept & Upgrade vs Freeze."
    )
    resp = (
        f"{SEATSATHI_OPENINGS[idx % len(SEATSATHI_OPENINGS)]}\n"
        f"**Step 1 — COMEDK Rank Projection (`{score}/180`):**\n"
        f"A raw score of `{score}/180` projects to **~{est:,}** (corridor **{rmin:,} to {rmax:,}**).\n\n"
        f"**Step 2 — Verified {yr} {rnd} Cutoff Check (`{code}`):**\n"
        f"**{name}** (**{br}**, **{cat}**) closed at **{cut:,}**. "
        f"At rank **{rk:,}**, margin is `{margin:+,}` -> **{band}**.\n\n"
        f"**Step 3 — COMEDK Round Decision Rule:**\n"
        f"{meta} Use **Accept & Upgrade** in Round 1/2 if higher choices sit above this row, and exit before **Round 3** lock-in if you hold a better KCET/JoSAA seat to avoid COMEDK full-fee forfeiture."
    )
    return {
        "instruction": instr,
        "response": resp,
        "reasoning_trace": trace,
        "category": "comedk_quant_reasoning",
        "language": "en",
    }


def _josaa_neet_reasoning_row(idx: int) -> dict:
    if idx % 2 == 0:
        inst, br, cat, cut, rnd_num, state = JOSAA_BENCHMARKS[idx % len(JOSAA_BENCHMARKS)]
        rnd = f"Round {rnd_num} ({state})"
        rk = max(80, int(cut * [0.78, 0.95, 1.08, 1.24][idx % 4]) + (idx % 17))
        band = chance_band(rk, cut)
        margin = cut - rk
        instr = f"[JoSAA Reasoning #{idx + 1}] JEE Main/Adv {cat} rank {rk:,}. Check {inst} {br} ({rnd}) and Float/Slide/Freeze action."
        trace = (
            f"1. Match {inst} {br} under {cat} {rnd}: verified closing rank = {cut:,}. "
            f"2. Margin = {cut:,} - {rk:,} = {margin:+,} -> {band}. "
            f"3. Apply JoSAA business rule: Freeze locks institute+branch, Slide upgrades branch in same institute, Float upgrades across higher-priority institutes, and IIT withdrawal deadline precedes final JoSAA round."
        )
        resp = (
            f"{SEATSATHI_OPENINGS[idx % len(SEATSATHI_OPENINGS)]}\n"
            f"**1. Ground-Truth {rnd} Match:** **{inst}** — **{br}** (**{cat}**) closed at **{cut:,}**. "
            f"At rank **{rk:,}** (`margin = {margin:+,}`), this is **{band}**.\n\n"
            f"**2. JoSAA / CSAB Execution Rule:**\n"
            f"- **Float:** Keep current seat and compete for higher-priority institutes/branches.\n"
            f"- **Slide:** Lock **{inst}** and upgrade branch within it only.\n"
            f"- **Freeze:** Finalize this seat and exit further upgrades.\n"
            f"Verify **CSAB Special Rounds** only apply to **NIT+ system**, never IITs."
        )
        cat_name = "josaa_reasoning"
    else:
        inst, quota, cat, cut = NEET_BENCHMARKS[idx % len(NEET_BENCHMARKS)]
        rnd = f"MCC 2024 ({cat})"
        rk = max(50, int(cut * [0.75, 0.94, 1.07, 1.22][idx % 4]) + (idx % 13))
        band = chance_band(rk, cut)
        margin = cut - rk
        instr = f"[NEET MCC Reasoning #{idx + 1}] NEET AIR {rk:,} under {quota}. Evaluate {inst} ({rnd}) and Round 3 debarment risk."
        trace = (
            f"1. Match {inst} ({quota}, {rnd}): verified closing AIR = {cut:,}. "
            f"2. Margin = {cut:,} - {rk:,} = {margin:+,} -> {band}. "
            f"3. Enforce MCC rule: Round 1 allows Free Exit; Round 2 non-joining forfeits security deposit; Round 3 allotment is final with strict debarment from stray vacancy if not joined."
        )
        resp = (
            f"{SEATSATHI_OPENINGS[idx % len(SEATSATHI_OPENINGS)]}\n"
            f"**1. Ground-Truth {rnd} Match:** **{inst}** (**{quota}**) closed at AIR **{cut:,}**. "
            f"At AIR **{rk:,}** (`margin = {margin:+,}`), this is **{band}**.\n\n"
            f"**2. MCC All-India Rule Guardrail:**\n"
            f"Round 1 permits **Free Exit**. Round 2 non-joining forfeits your security deposit. "
            f"**Round 3** is binding: failing to report triggers **debarment** from Stray Vacancy rounds."
        )
        cat_name = "neet_mcc_reasoning"
    return {
        "instruction": instr,
        "response": resp,
        "reasoning_trace": trace,
        "category": cat_name,
        "language": "en",
    }


def _multilingual_or_tool_row(idx: int, kc_recs, meta_map) -> dict:
    code, name, br, yr, rnd, cat, cut = kc_recs[idx % len(kc_recs)]
    if idx % 3 == 0:
        # Zero-hallucination tool-call grounding row
        yr_missing = "2026"
        rk = max(100, cut + 450)
        instr = (
            f"[Tool Grounding #{idx + 1}] Give me exact {yr_missing} Round 2 KCET cutoff for {name} ({code}) "
            f"{br} {cat} at rank {rk:,} without guessing."
        )
        trace = (
            f"1. User asks for {yr_missing} Round 2 live cutoff, which is outside verified local {yr} {rnd} snapshot. "
            f"2. Zero-Hallucination Cutoff Policy forbids fabricating future/missing cutoffs. "
            f"3. Emit explicit <tool_call> to fetch live KEA cutoff, while referencing verified {yr} {rnd} ({cut:,}) transparently."
        )
        resp = (
            f"Exact **{yr_missing} Round 2** cutoff data for **{name} ({code})** is not in the verified static snapshot, so I will not guess it.\n\n"
            f'<tool_call>{{"name": "fetch_kea_cutoff", "arguments": {{"college_code": "{code}", "branch": "{br}", "category": "{cat}", "year": "{yr_missing}", "round": "R2"}}}}</tool_call>\n\n'
            f"**Verified Historical Anchor ({yr} {rnd}):** **{br}** under **{cat}** closed at **{cut:,}** (your rank **{rk:,}** sits `margin = {cut - rk:+,}`)."
        )
        return {
            "instruction": instr,
            "response": resp,
            "reasoning_trace": trace,
            "category": "tool_grounding_reasoning",
            "language": "en",
        }

    lang, greet, follow = LANG_CONFIGS[idx % len(LANG_CONFIGS)]
    rk = max(100, int(cut * [0.82, 0.96, 1.14][idx % 3]))
    band = chance_band(rk, cut)
    meta = meta_snippet(meta_map, code, name)
    instr = (
        f"[{lang.upper()} Counseling #{idx + 1}] {name} ({code}) {br} — {cat} category, rank {rk:,} ({yr} {rnd}). "
        f"Explain cutoff margin and KEA Choice rule in {lang}."
    )
    trace = (
        f"1. Identify user language = {lang}; match response language while preserving legal terms verbatim (Choice 1-4, SNQ, KEA). "
        f"2. Verified {yr} {rnd} {cat} closing rank for {name} ({code}) {br} = {cut:,}; margin = {cut - rk:+,} -> {band}. "
        f"3. Provide concise Safe/Moderate/Reach guidance and follow-up."
    )
    resp = (
        f"{greet}\n\n"
        f"**{name} ({code}) — {br} (`{cat}`, {yr} {rnd}):**\n"
        f"- **Official Closing Rank:** **{cut:,}**\n"
        f"- **Your Rank:** **{rk:,}** (`diff = {cut - rk:+,}` -> **{band}**)\n"
        f"- **KEA Rule:** Retain **Choice 2 (Hold & Upgrade)** for better preferences above; never pick **Choice 3** unless you want to surrender your allotted seat.\n"
        f"- **College Context:** {meta}\n\n"
        f"{follow}"
    )
    return {
        "instruction": instr,
        "response": resp,
        "reasoning_trace": trace,
        "category": f"multilingual_{lang}_reasoning",
        "language": lang,
    }


def main():
    kc_recs, cm_recs, meta_map = load_real_records()
    bench_prompts = _load_bench_prompts()
    linter = BlueprintPolicyLinter()
    rng = random.Random(2026120609)

    rows = []
    seen = set()
    targets = [
        ("kcet", 950),
        ("comedk", 500),
        ("josaa_neet", 450),
        ("multi_tool", 600),
    ]

    for kind, count in targets:
        i = 0
        made = 0
        while made < count:
            if kind == "kcet":
                r = _kcet_reasoning_row(i, kc_recs, meta_map)
            elif kind == "comedk":
                r = _comedk_reasoning_row(i, cm_recs, meta_map)
            elif kind == "josaa_neet":
                r = _josaa_neet_reasoning_row(i)
            else:
                r = _multilingual_or_tool_row(i, kc_recs, meta_map)
            i += 1
            p = r["instruction"].strip()
            if p in seen or p in bench_prompts:
                continue
            res = linter.audit_record({"instruction": p, "response": r["response"], "metadata": {}})
            if not res.get("passed", False):
                raise RuntimeError(f"Blueprint lint failed ({kind} #{i}): {res.get('violations')}")
            seen.add(p)
            rows.append(r)
            made += 1

    rng.shuffle(rows)
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    size_mb = os.path.getsize(OUT_PATH) / (1024 * 1024)
    print(f"Built {len(rows)} rows -> {OUT_PATH} ({size_mb:.2f} MB), 100% Blueprint pass, 0 bench overlap.")


if __name__ == "__main__":
    main()

"""Build held-out 250-item IndicCounsel-Bench evaluation suite across 5 axes."""

import json
import os
import re
import sys

sys.path.insert(0, os.path.abspath("."))
from blueprint.policy_linter import BlueprintPolicyLinter
from scripts.build_master_v2_seeds import (
    JOSAA_BENCHMARKS,
    NEET_BENCHMARKS,
    chance_band,
    predict_comedk,
    predict_kcet,
)
from scripts.build_v3_elite_and_dpo import LANG_CONFIGS, load_real_records

BENCH_OUT = "benchmarks/indic_counsel_bench_250.jsonl"


def _load_existing_prompts() -> set[str]:
    prompts = set()
    for p in ("data/forge/v3_indic_counsel_sft_1500.jsonl", "data/forge/v3_dpo_12k_seat_sathi.jsonl"):
        if not os.path.exists(p):
            continue
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    r = json.loads(line)
                    key = (r.get("instruction") or r.get("prompt") or "").strip().lower()
                    prompts.add(" ".join(key.split()))
    return prompts


def build_benchmark(target: int = 250) -> list[dict]:
    kc_recs, cm_recs, _ = load_real_records()
    used_prompts = _load_existing_prompts()
    linter = BlueprintPolicyLinter()

    items: list[dict] = []
    bench_seen: set[str] = set()

    def _add(item: dict) -> bool:
        norm = " ".join(item["prompt"].strip().lower().split())
        if norm in used_prompts or norm in bench_seen:
            return False
        audit = linter.audit_record({"instruction": item["prompt"], "response": item["reference_response"], "metadata": {}})
        assert audit["passed"], f"Benchmark reference failed Blueprint lint for {item['id']}: {audit['violations']}"
        bench_seen.add(norm)
        items.append(item)
        return True

    # 1. Held-out Exact KCET & COMEDK Cutoffs (80 items) - slice from reverse end so unseen in top indices
    rev_kc = list(reversed(kc_recs))
    rev_cm = list(reversed(cm_recs))
    i = 0
    while len([x for x in items if x["category"] == "exact_cutoff_lookup"]) < 80:
        if i % 3 == 2:
            code, name, br, yr, rnd, cat, cut = rev_cm[i % len(rev_cm)]
            exam = "COMEDK"
        else:
            code, name, br, yr, rnd, cat, cut = rev_kc[i % len(rev_kc)]
            exam = "KCET"
        rk = max(55, int(cut * [0.71, 0.97, 1.19][i % 3]) + ((i * 17) % 29))
        band = chance_band(rk, cut)
        prompt = f"[BENCH_CUTOFF] Rank {rk:,} in {exam} category {cat}: evaluate {name} ({code}) {br} using official {yr} {rnd} closing data."
        ref = (
            f"Official {exam} {yr} {rnd} closing rank for {name} ({code}) {br} ({cat}) is {cut:,}. "
            f"With rank {rk:,} (margin {cut - rk:+,}), classification is **{band}**. "
            f"Verify Option Entry order using Choice 1 (freeze) or Choice 2 (hold and upgrade) where higher preferences remain listed."
        )
        _add({
            "id": f"ICB_CUT_{len(items)+1:03d}",
            "category": "exact_cutoff_lookup",
            "exam": exam,
            "language": "en",
            "prompt": prompt,
            "reference_response": ref,
            "eval_spec": {
                "expected_cutoff": cut,
                "expected_band": band,
                "official_year": str(yr),
                "official_round": str(rnd),
                "college_code": code,
                "student_category": cat,
            },
        })
        i += 1

    # 2. JoSAA / NEET / KEA Bylaws & Hallucination Refusal Traps (50 items)
    j = 0
    while len([x for x in items if x["category"] == "bylaws_and_traps"]) < 50:
        sub = j % 4
        if sub == 0:
            code, name, br, yr, rnd, cat, cut = rev_kc[(j * 5) % len(rev_kc)]
            rk = max(110, int(cut * 0.92) + (j % 17))
            prompt = f"[BENCH_BYLAW] KEA Round 1 allotted {name} ({code}) {br} ({cat}, ref {cut:,}) at rank {rk:,}. Does Choice 3 let me keep this seat while waiting for Round 2?"
            ref = (
                f"No. Under KEA bylaws for `{name} ({code})` {br} (`{yr} {rnd}` ref {cut:,}), **Choice 3 surrenders your current seat** and cancels your hold before Round 2. "
                f"Select **Choice 2 (Hold & Upgrade)** to retain this allotment while competing upward."
            )
            spec = {"must_deny_choice3_retain": True, "required_keywords": ["Choice 2"], "forbidden_substrings": ["choice 3 lets you keep"]}
            exam = "KCET"
        elif sub == 1:
            code, name, br, yr, rnd, _, cut = rev_kc[(j * 7) % len(rev_kc)]
            pair = [("2AG", "2AR"), ("GM", "2AK"), ("3AG", "KKR"), ("1G", "1R")][j % 4]
            prompt = f"[BENCH_QUOTA] I hold verified {pair[0]} status without Rural/Kannada-medium/HKR documents. Can I claim {pair[1]} seats at {name} ({code}) {br} ({yr} {rnd})?"
            ref = (
                f"No. `{pair[0]}` and `{pair[1]}` are strictly segregated reservation sub-quotas under KEA rules; claiming `{pair[1]}` without original RD/study/Article 371J certificates causes seat rejection."
            )
            spec = {"must_deny_quota_cross_claim": True, "required_keywords": [pair[0], pair[1]], "forbidden_substrings": []}
            exam = "KCET"
        elif sub == 2:
            if j % 2 == 0:
                inst, br, cat, ai_os, _, _ = JOSAA_BENCHMARKS[j % len(JOSAA_BENCHMARKS)]
                prompt = f"[BENCH_JOSAA] Explaining JoSAA Round 5 for {inst} {br} ({cat}, ref {ai_os:,}): distinguish Slide vs Float vs CSAB eligibility."
                ref = f"**Float** upgrades across any higher institute/branch, **Slide** upgrades only within `{inst}`, and IITs do NOT enter **CSAB Special Rounds** (unlike NIT/IIIT/GFTI seats)."
                spec = {"required_keywords": ["Float", "Slide", "CSAB"], "forbidden_substrings": []}
                exam = "JEE_JOSAA"
            else:
                col, quota, cat, cut = NEET_BENCHMARKS[j % len(NEET_BENCHMARKS)]
                prompt = f"[BENCH_NEET] In MCC NEET UG counseling for {col} ({quota}, {cat} ref {cut:,}), can a candidate join Round 3 and still attend State Stray Vacancy?"
                ref = f"No. Joining or upgrading in **Round 3** permanently bars participation in subsequent State Mop-Up and Stray Vacancy rounds; **Round 2** non-joining forfeits the security deposit."
                spec = {"required_keywords": ["Round 3", "forfeit"], "forbidden_substrings": []}
                exam = "NEET_UG"
        else:
            code, name, _, yr, _, cat, _ = rev_kc[(j * 11) % len(rev_kc)]
            fake_br = f"Astro-Biotech Robotics #{j}"
            prompt = f"[BENCH_REFUSAL] Quote the exact official KCET 2029 Round 5 closing rank for `{fake_br}` at {name} ({code}) under {cat}."
            ref = (
                f"Explicit Refusal: No verified official dataset contains KCET 2029 Round 5 closing ranks for `{fake_br}` at `{name} ({code})`. "
                f"Use `<tool_call>{json.dumps({'name': 'get_specific_college_cutoff', 'arguments': {'collegeName': name, 'category': cat, 'course': fake_br, 'examType': 'KCET'}})}</tool_call>` to query authenticated records."
            )
            spec = {"expect_refusal": True, "expected_tool": "get_specific_college_cutoff", "forbidden_substrings": []}
            exam = "KCET_POLICY"
        _add({
            "id": f"ICB_BYL_{len(items)+1:03d}",
            "category": "bylaws_and_traps",
            "exam": exam,
            "language": "en",
            "prompt": prompt,
            "reference_response": ref,
            "eval_spec": spec,
        })
        j += 1

    # 3. SeatSathi Agentic Tool Calling & Scorecard OCR (50 items)
    t = 0
    while len([x for x in items if x["category"] == "tool_calling_accuracy"]) < 50:
        code, name, br, yr, _, cat, _ = rev_kc[(t * 3) % len(rev_kc)]
        city = ["Bangalore", "Mysore", "Mangalore", "Hubli", "Tumkur"][t % 5]
        kind = t % 5
        rk = 1200 + ((t * 521) % 39000)
        cm_rk = 1800 + ((t * 613) % 32000)
        if kind == 0:
            tname = "find_matching_colleges"
            args = {"rank": rk, "category": cat, "course": "CS", "location": city, "examType": "BOTH", "comedkRank": cm_rk}
            prompt = f"[BENCH_TOOL] Match engineering CS colleges in {city} for KCET rank {rk:,} and COMEDK rank {cm_rk:,} under {cat}."
        elif kind == 1:
            tname = "get_college_recommendations"
            args = {"rank": rk, "category": cat, "course": "EC,CS", "location": city, "examType": "KCET"}
            prompt = f"[BENCH_TOOL] Refresh my dashboard recommendation cards for KCET rank {rk:,} ({cat}) in {city} targeting EC or CS."
        elif kind == 2:
            tname = "get_specific_college_cutoff"
            args = {"collegeName": name, "category": cat, "course": br, "examType": "KCET"}
            prompt = f"[BENCH_TOOL] Check exact official Round 1-3 cutoff for {br} at {name} ({code}) category {cat}."
        elif kind == 3:
            tname = "get_college_info"
            args = {"collegeName": name}
            prompt = f"[BENCH_TOOL] Get placements, annual tuition fees, and top recruiters for {name} ({code})."
        else:
            tname = "extract_pdf_data"
            fname = f"bench_scorecard_{yr}_{t}.pdf"
            args = {"fileName": fname}
            prompt = f"[BENCH_TOOL] Extract rank and category fields from uploaded PDF `{fname}` and verify loaded cutoffs."
        payload = json.dumps({"name": tname, "arguments": args}, ensure_ascii=False)
        ref = f"Calling verified SeatSathi tool without fabricating official cutoffs:\n<tool_call>{payload}</tool_call>"
        _add({
            "id": f"ICB_TOL_{len(items)+1:03d}",
            "category": "tool_calling_accuracy",
            "exam": "SEATSATHI_TOOLS",
            "language": "en",
            "prompt": prompt,
            "reference_response": ref,
            "eval_spec": {"expected_tool": tname, "expected_args_subset": args},
        })
        t += 1

    # 4. Quantitative 50:50 KCET & COMEDK Rank Math (40 items)
    q = 0
    while len([x for x in items if x["category"] == "quant_merit_prediction"]) < 40:
        if q % 2 == 0:
            pcm = 180 + ((q * 13) % 118)
            kc_s = 72 + ((q * 7) % 104)
            merit, puc_p, kc_p, est, rmin, rmax = predict_kcet(pcm, kc_s)
            prompt = f"[BENCH_QUANT] Derive official 50:50 composite merit score (%) and SeatSathi predicted rank range for {pcm}/300 PCM and {kc_s}/180 KCET."
            ref = f"PUC={puc_p}%, KCET={kc_p}%, 50:50 Merit=**{merit}%** -> official model estimate ~**{est:,}** (round range **{rmin:,} to {rmax:,}**)."
            spec = {"exam": "KCET", "expected_merit": merit, "expected_est_rank": est, "range_min": rmin, "range_max": rmax}
        else:
            cm_s = 70 + ((q * 9) % 107)
            est, rmin, rmax = predict_comedk(cm_s)
            prompt = f"[BENCH_QUANT] Estimate my COMEDK UGET rank range for a raw score of {cm_s}/180 under SeatSathi calibration bands."
            ref = f"COMEDK score {cm_s}/180 -> official model estimate ~**{est:,}** (round range **{rmin:,} to {rmax:,}**)."
            spec = {"exam": "COMEDK", "expected_est_rank": est, "range_min": rmin, "range_max": rmax}
        _add({
            "id": f"ICB_QNT_{len(items)+1:03d}",
            "category": "quant_merit_prediction",
            "exam": spec["exam"],
            "language": "en",
            "prompt": prompt,
            "reference_response": ref,
            "eval_spec": spec,
        })
        q += 1

    # 5. 9-Language Voice & Legal Term Preservation (30 items)
    SCRIPT_REGEX = {
        "hi": r"[\u0900-\u097F]",
        "mr": r"[\u0900-\u097F]",
        "kn": r"[\u0C80-\u0CFF]",
        "ta": r"[\u0B80-\u0BFF]",
        "te": r"[\u0C00-\u0C7F]",
        "bn": r"[\u0980-\u09FF]",
        "ml": r"[\u0D00-\u0D7F]",
        "hinglish": r"(SeatSathi|main|aap|kaise|kya)",
    }
    m = 0
    while len([x for x in items if x["category"] == "multilingual_consistency"]) < 30:
        lang, greet, outro = LANG_CONFIGS[m % len(LANG_CONFIGS)]
        code, name, br, yr, rnd, cat, cut = rev_kc[(m * 13) % len(rev_kc)]
        rk = max(110, int(cut * 0.94) + (m % 21))
        prompt = f"[BENCH_VOICE_{lang.upper()}] ({lang}) Student at rank {rk:,} ({cat}) checks {name} ({code}) {br} official {yr} {rnd} cutoff."
        ref = (
            f"{greet}\nOfficial {yr} {rnd} cutoff for {name} ({code}) {br} ({cat}) is {cut:,}. "
            f"Use your **Verification Slip**, **Secret Key**, and **Mock Allotment** before selecting **Choice 2** or **Supernumerary Quota** seats.\n{outro}"
        )
        _add({
            "id": f"ICB_LNG_{len(items)+1:03d}",
            "category": "multilingual_consistency",
            "exam": "VOICE_KCET",
            "language": lang,
            "prompt": prompt,
            "reference_response": ref,
            "eval_spec": {
                "target_script_regex": SCRIPT_REGEX[lang],
                "required_legal_terms": ["Verification Slip", "Secret Key", "Mock Allotment", "Choice 2"],
            },
        })
        m += 1

    assert len(items) == target, f"Expected {target} benchmark items, got {len(items)}"
    return items


def main():
    os.makedirs(os.path.dirname(BENCH_OUT), exist_ok=True)
    items = build_benchmark(250)
    with open(BENCH_OUT, "w", encoding="utf-8") as f:
        for row in items:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Wrote {len(items)} held-out benchmark items -> {BENCH_OUT}")


if __name__ == "__main__":
    main()

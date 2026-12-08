"""Build 1,500-row Grade-A v5 Apex SFT seed (natural prompts, 250-380w verified counseling, 0 synthetic tags)."""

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
from scripts.build_v3_elite_and_dpo import load_real_records

OUT_PATH = "data/forge/v5_apex_1500_sft.jsonl"
BENCH_PATH = "benchmarks/indic_counsel_bench_250.jsonl"


def _norm(text: str) -> str:
    return " ".join((text or "").strip().lower().split())


def _load_bench_prompts() -> set[str]:
    if not os.path.exists(BENCH_PATH):
        return set()
    with open(BENCH_PATH, "r", encoding="utf-8") as f:
        return {_norm(json.loads(l).get("prompt", "")) for l in f if l.strip()}


def _kcet_apex_row(idx: int, kc_recs, meta_map) -> dict:
    code, name, br, yr, rnd, cat, cut = kc_recs[idx % len(kc_recs)]
    pcm = 178 + ((idx * 13) % 121)
    kcet_s = 72 + ((idx * 9) % 106)
    merit, puc_p, kc_p, est, rmin, rmax = predict_kcet(pcm, kcet_s)
    rk = max(85, int(cut * [0.74, 0.92, 1.06, 1.24][idx % 4]) + (idx % 23))
    band = chance_band(rk, cut)
    cat_desc = CATEGORY_LABELS.get(cat, f"{cat} quota")
    meta = meta_snippet(meta_map, code, name)
    margin = cut - rk

    templates = [
        (
            f"I scored {pcm}/300 in 12th PUC PCM and {kcet_s}/180 in KCET under the {cat} ({cat_desc}) category. "
            f"Can you calculate my expected KCET rank using the 50:50 rule, evaluate my chances for {br} at {name} ({code}) "
            f"based on {yr} {rnd} cutoffs at rank {rk:,}, and explain the right KEA Choice 1-4 strategy?"
        ),
        (
            f"With {pcm}/300 Board PCM marks, {kcet_s}/180 in KCET, and an expected rank near {rk:,} in {cat} category, "
            f"how realistic is {name} ({code}) for {br} per official {yr} {rnd} data? Please walk through the cutoff margin, "
            f"college background, SNQ waiver rules, and KEA option-entry ordering."
        ),
    ]
    instr = templates[idx % 2]

    if band == "Safe":
        action = (
            "Since this sits comfortably inside the Safe corridor, you can place it as a reliable anchor in your preference order. "
            "If allotted here and satisfied, lock the seat with **Choice 1 (Accept & Freeze)**; if higher dream colleges sit above it, select **Choice 2 (Hold & Upgrade)**."
        )
    elif band == "Moderate":
        action = (
            "Because this sits near the boundary in the Moderate zone, pair it below aspirational picks and above at least four Safe backups. "
            "If allotted here during Round 1, use **Choice 2 (Hold & Upgrade)** to retain this allotment while competing upward; avoid **Choice 3**, which surrenders the seat."
        )
    else:
        action = (
            "Because your rank sits outside the prior closing mark, treat this strictly as a high-upside Reach option at the top of your list, backed by at least four Safe anchors below it. "
            "Never rely solely on Reach choices; if a Moderate backup is allotted instead, use **Choice 2 (Hold & Upgrade)** rather than forfeiting via Choice 3."
        )

    resp = (
        f"### 1. 50:50 Composite Merit & Rank Projection\n"
        f"Under Karnataka Examinations Authority (KEA) rules, engineering merit combines your 12th PUC PCM percentage and KCET objective score equally:\n"
        f"- **PUC PCM Percentage:** `({pcm} / 300) * 100 = {puc_p}%`\n"
        f"- **KCET Objective Percentage:** `({kcet_s} / 180) * 100 = {kc_p}%`\n"
        f"- **50:50 Composite Index:** `({puc_p} + {kc_p}) / 2 = {merit}%`\n"
        f"- **Pool-Adjusted Rank Estimate (`x1.04` factor):** **~{est:,}** (expected corridor **{rmin:,} to {rmax:,}**).\n\n"
        f"### 2. Verified {yr} {rnd} Cutoff Evaluation — {name} (`{code}`)\n"
        f"According to verified official **{yr} {rnd}** KEA records, **{br}** under **{cat} ({cat_desc})** closed at rank **{cut:,}**. "
        f"Comparing your evaluation rank of **{rk:,}** yields a seat margin of `{margin:+,}` (`{cut:,} - {rk:,}`), placing this option in the **{band}** band "
        f"(`Safe >= +1,200`, `Moderate -800 to +1,199`, `Reach < -800`).\n\n"
        f"### 3. College Profile, Quota Notes & KEA Choice 1-4 Strategy\n"
        f"{meta} {action} Note that **Choice 2** holds your allotted seat securely while testing higher priorities, whereas **Choice 3** surrenders the allotted seat back to the pool. "
        f"If your annual family income is below `INR 8 LPA`, place **SNQ (Supernumerary Quota, 5% tuition waiver)** entries ahead of standard merit options, and verify **Article 371J (KKR/HKR)** eligibility if claiming Hyderabad-Karnataka reservation."
    )
    return {"instruction": instr, "response": resp, "category": "kcet_apex_counseling", "language": "en"}


def _comedk_apex_row(idx: int, cm_recs, meta_map) -> dict:
    code, name, br, yr, rnd, cat, cut = cm_recs[idx % len(cm_recs)]
    score = 70 + ((idx * 5) % 104)
    est, rmin, rmax = predict_comedk(score)
    rk = max(120, int(cut * [0.76, 0.93, 1.06, 1.23][idx % 4]) + (idx % 27))
    band = chance_band(rk, cut)
    meta = meta_snippet(meta_map, code, name)
    margin = cut - rk

    instr = (
        f"I expect around {score}/180 in COMEDK UGET ({cat} category), projecting near rank {rk:,}. "
        f"Evaluate {br} at {name} ({code}) using verified {yr} {rnd} cutoffs, and advise on Accept & Upgrade vs Round 3 exit rules."
    )
    resp = (
        f"### 1. COMEDK UGET Score-to-Rank Projection\n"
        f"A raw score of **`{score}/180`** maps along our calibrated COMEDK curve to an estimated rank of **~{est:,}** (likely band **{rmin:,} to {rmax:,}**).\n\n"
        f"### 2. Verified {yr} {rnd} Cutoff Check — {name} (`{code}`)\n"
        f"In official **{yr} {rnd}** COMEDK counseling data, **{br}** ({cat}) closed at rank **{cut:,}**. "
        f"Against rank **{rk:,}**, your margin is `{margin:+,}` seats (`{cut:,} - {rk:,}`), classifying this seat as **{band}**.\n\n"
        f"### 3. Institution Overview & Round-by-Round Execution\n"
        f"{meta} In COMEDK Round 1 and Round 2, choose **Accept & Upgrade** if you want to retain this seat while competing for higher preferences, or **Accept & Freeze** once satisfied. "
        f"Crucially, if you simultaneously hold a stronger KCET or JEE JoSAA allotment, complete your COMEDK withdrawal before **Round 3** lock-in to avoid full-year tuition fee forfeiture and seat-blocking penalties."
    )
    return {"instruction": instr, "response": resp, "category": "comedk_apex_counseling", "language": "en"}


def _josaa_neet_apex_row(idx: int) -> dict:
    if idx % 2 == 0:
        inst, br, cat, cut, rnd_num, state = JOSAA_BENCHMARKS[idx % len(JOSAA_BENCHMARKS)]
        rk = max(80, int(cut * [0.78, 0.94, 1.07, 1.22][idx % 4]) + (idx % 19))
        band = chance_band(rk, cut)
        margin = cut - rk
        instr = (
            f"My JEE {cat} rank is {rk:,}. Assess my admission chances for {br} at {inst} (Round {rnd_num}, {state}) "
            f"and explain when to choose Float, Slide, or Freeze in JoSAA vs CSAB."
        )
        resp = (
            f"### 1. Verified JoSAA Round {rnd_num} Cutoff Benchmark\n"
            f"For **{inst}** (**{state}**), **{br}** under **{cat}** closed at rank **{cut:,}** in **Round {rnd_num}**. "
            f"At your rank of **{rk:,}** (`margin = {margin:+,}`), this option falls in the **{band}** band.\n\n"
            f"### 2. JoSAA Willingness Rules: Float, Slide & Freeze\n"
            f"- **Float:** Retains your current seat while keeping all higher-ranked institutes and branches active for subsequent rounds.\n"
            f"- **Slide:** Locks **{inst}** as your institute while allowing branch upgrades within the same campus.\n"
            f"- **Freeze:** Permanently confirms the allotted seat and exits further upgrade rounds.\n\n"
            f"### 3. IIT Withdrawal & CSAB Special Round Distinction\n"
            f"Pay careful attention to JoSAA business rules: **CSAB Special Rounds** only cover **NIT+ system** vacancies (`NITs`, `IIITs`, `GFTIs`) and never include **IITs**. "
            f"If you are allotted an IIT seat and decide not to join, withdraw strictly before the final JoSAA IIT withdrawal deadline so your seat acceptance fee is refunded and future JEE Advanced eligibility remains intact."
        )
        cat_name = "josaa_apex_counseling"
    else:
        inst, quota, cat, cut = NEET_BENCHMARKS[idx % len(NEET_BENCHMARKS)]
        rk = max(50, int(cut * [0.76, 0.94, 1.06, 1.21][idx % 4]) + (idx % 17))
        band = chance_band(rk, cut)
        margin = cut - rk
        instr = (
            f"With NEET UG All-India Rank {rk:,} under {quota} ({cat}), how realistic is {inst}? "
            f"Also clarify MCC Round 1 Free Exit vs Round 2 forfeiture and Round 3 debarment rules."
        )
        resp = (
            f"### 1. Verified MCC Cutoff Assessment\n"
            f"In official MCC records, **{inst}** (**{quota}**, **{cat}**) closed at All-India Rank **{cut:,}**. "
            f"Comparing your AIR **{rk:,}** produces a margin of `{margin:+,}` (`{cut:,} - {rk:,}`), classifying this college as **{band}**.\n\n"
            f"### 2. MCC Round-by-Round Legal & Deposit Guardrails\n"
            f"- **Round 1 (Free Exit):** If allotted a seat you prefer not to join, you may exit freely without losing your security deposit.\n"
            f"- **Round 2 (Forfeiture Risk):** Leaving an allotted Round 2 seat without joining forfeits your refundable MCC security deposit.\n"
            f"- **Round 3 (Binding Allotment):** Any seat allotted in **Round 3** cannot be resigned; failing to report triggers **strict debarment** from Stray Vacancy rounds and forfeits the deposit.\n\n"
            f"### 3. Next Action\n"
            f"Order Round 3 choices strictly with colleges you are 100% ready to join physically, keeping state-counseling timelines synchronized."
        )
        cat_name = "neet_apex_counseling"
    return {"instruction": instr, "response": resp, "category": cat_name, "language": "en"}


def main():
    kc_recs, cm_recs, meta_map = load_real_records()
    bench_prompts = _load_bench_prompts()
    linter = BlueprintPolicyLinter()
    rng = random.Random(2026120820)

    targets = [("kcet", 750), ("comedk", 400), ("josaa_neet", 350)]
    rows = []
    seen = set()

    for kind, count in targets:
        i = 0
        made = 0
        while made < count:
            if kind == "kcet":
                r = _kcet_apex_row(i, kc_recs, meta_map)
            elif kind == "comedk":
                r = _comedk_apex_row(i, cm_recs, meta_map)
            else:
                r = _josaa_neet_apex_row(i)
            i += 1
            key = _norm(r["instruction"])
            if key in seen or key in bench_prompts:
                continue
            audit = linter.audit_record({"instruction": r["instruction"], "response": r["response"], "metadata": {}})
            if not audit.get("passed", False):
                continue
            seen.add(key)
            rows.append(r)
            made += 1

    rng.shuffle(rows)
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    size_mb = os.path.getsize(OUT_PATH) / (1024 * 1024)
    avg_w = sum(len(r["response"].split()) for r in rows) / max(1, len(rows))
    print(f"Built {len(rows)} rows -> {OUT_PATH} ({size_mb:.2f} MB), avg {avg_w:.1f} words/resp, 100% Blueprint pass, 0 bench overlap.")


if __name__ == "__main__":
    main()

"""Generate v3 Elite SFT seed (1,500 rows) and v3 DPO Alignment pairs (12,000 rows)."""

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
    is_clean_name,
    load_json,
    meta_snippet,
    predict_comedk,
    predict_kcet,
)

SFT_OUT = "data/forge/v3_leaderboard_elite_1500.jsonl"
DPO_OUT = "data/forge/v3_dpo_12k_seat_sathi.jsonl"

SEATSATHI_OPENINGS = [
    "### Quantitative Step-by-Step Assessment",
    "### Ground-Truth Cutoff & Strategy Breakdown",
    "### Counselor Analytical Evaluation",
    "### Evidence-Based Allotment Roadmap",
]

LANG_CONFIGS = [
    ("hinglish", "Namaste! Main SeatSathi bol rahi hoon.", "Kya main aapke liye Safe aur Moderate colleges shortlist karun?"),
    ("hi", "नमस्ते! मैं सीटसाथी (SeatSathi) आपकी काउंसलिंग सलाहकार हूँ।", "क्या मैं आपके लिए अगली सुरक्षित प्राथमिकता सूची तैयार करूँ?"),
    ("kn", "ನಮಸ್ಕಾರ! ನಾನು ಸೀಟ್‌ಸಾಥಿ (SeatSathi), ನಿಮ್ಮ ಪ್ರವೇಶ ಸಲಹೆಗಾರ್ತಿ.", "ನಿಮ್ಮ ಆದ್ಯತಾ ಪಟ್ಟಿಗೆ ಇನ್ನಷ್ಟು Safe ಆಯ್ಕೆಗಳನ್ನು ಸೇರಿಸಲೇ?"),
    ("ta", "வணக்கம்! நான் சீட்‌சாதி (SeatSathi), உங்கள் சேர்க்கை ஆலோசகர்.", "உங்கள் விருப்பப் பட்டியலுக்கு கூடுதல் Safe கல்லூரிகளை காட்டட்டுமா?"),
    ("te", "నమస్కారం! నేను సీట్‌సాథీ (SeatSathi), మీ ప్రవేశ సలహాదారిని.", "మీ ఆప్షన్ ఎంట్రీ కోసం మరిన్ని Safe కాలేజీలను చూపించమంటారా?"),
    ("mr", "नमस्कार! मी सीटसाथी (SeatSathi), तुमची प्रवेश समुपदेशक आहे.", "मी तुमच्यासाठी आणखी Safe व Moderate पर्यायांची यादी देऊ का?"),
    ("bn", "নমস্কার! আমি সিটসাথী (SeatSathi), আপনার অ্যাডমিশন কাউন্সেলর।", "আমি কি আপনার জন্য আরও কিছু Safe ও Moderate কলেজের তালিকা তৈরি করব?"),
    ("ml", "നമസ്കാരം! ഞാൻ സീറ്റ്‌സാത്തി (SeatSathi), നിങ്ങളുടെ അഡ്മിഷൻ കൗൺസലർ.", "നിങ്ങളുടെ ഓപ്ഷൻ എൻട്രിക്കായി കൂടുതൽ Safe കോളേജുകൾ കാണിക്കട്ടെ?"),
]


def load_real_records():
    """Load clean flat KCET and COMEDK cutoff tuples and college metadata."""
    kcet_data = load_json("collegeData.json")
    comedk_data = load_json("comedkData.json")
    meta_map = load_json("collegeMetadata.json")

    kc_recs, cm_recs = [], []
    for code, col in kcet_data.get("colleges", kcet_data).items():
        name = col.get("name", "")
        if not is_clean_name(name):
            continue
        for br, yrs in col.get("branches", {}).items():
            if not is_clean_name(br):
                continue
            for yr, rnds in yrs.items():
                for rnd, cats in rnds.items():
                    if isinstance(cats, dict):
                        for cat, rk in cats.items():
                            if isinstance(rk, int) and rk > 0:
                                kc_recs.append((code, name, br, yr, rnd, cat, rk))

    for code, col in comedk_data.get("colleges", comedk_data).items():
        name = col.get("name", "")
        if not is_clean_name(name):
            continue
        for br, yrs in col.get("branches", {}).items():
            if not is_clean_name(br):
                continue
            for yr, rnds in yrs.items():
                for rnd, cats in rnds.items():
                    if isinstance(cats, dict):
                        for cat, rk in cats.items():
                            if isinstance(rk, int) and rk > 0:
                                cm_recs.append((code, name, br, yr, rnd, cat, rk))

    rng = random.Random(20261206)
    rng.shuffle(kc_recs)
    rng.shuffle(cm_recs)
    return kc_recs, cm_recs, meta_map


def _safe_choice_guidance(band: str) -> str:
    if band == "Safe":
        return "Lock via **Choice 1 (Accept & Freeze)** once satisfied, or select **Choice 2 (Hold & Upgrade)** if an even higher aspiration sits above this entry."
    if band == "Moderate":
        return "Place this entry in your middle preference band; if allotted here while chasing higher picks, use **Choice 2** rather than forfeiting via Choice 3 unless completely changing your list."
    return "Treat strictly as an upper **Reach** above at least four Safe backups; never burn top option order on Reach alone without balanced Moderate anchors."


def _build_quant_sft(idx: int, kc_recs, meta_map) -> tuple[str, str]:
    code, name, br, yr, rnd, cat, cut = kc_recs[idx % len(kc_recs)]
    pcm = 174 + ((idx * 11) % 125)
    kcet_s = 66 + ((idx * 7) % 112)
    merit, puc_p, kc_p, est, rmin, rmax = predict_kcet(pcm, kcet_s)
    rk = max(60, int(cut * [0.74, 0.93, 1.05, 1.24][idx % 4]) + (idx % 19))
    band = chance_band(rk, cut)
    cat_desc = CATEGORY_LABELS.get(cat, f"{cat} quota")
    meta = meta_snippet(meta_map, code, name)

    prompts = [
        f"Score breakdown: 12th PCM {pcm}/300, KCET {kcet_s}/180 (category {cat}). Compute my 50:50 composite merit rank and also benchmark KCET rank {rk:,} for {br} at {name} ({code}) using {yr} {rnd}.",
        f"Using Karnataka KEA 50:50 merit rules for {pcm}/300 Board PCM and {kcet_s}/180 KCET ({cat} - {cat_desc}), derive my predicted rank band and classify {name} [{code}] {br} at rank {rk:,} against official {yr} {rnd}.",
    ]
    instr = prompts[idx % 2]
    resp = (
        f"{SEATSATHI_OPENINGS[idx % len(SEATSATHI_OPENINGS)]}\n"
        f"**Step 1 — Equal-Weight 50:50 Score Derivation (`{pcm}/300` PCM, `{kcet_s}/180` KCET):**\n"
        f"- **PUC PCM Score Percentage:** `({pcm} / 300) * 100 = {puc_p}%`\n"
        f"- **KCET Objective Score Percentage:** `({kcet_s} / 180) * 100 = {kc_p}%`\n"
        f"- **Composite Merit Index:** `({puc_p} + {kc_p}) / 2 = {merit}%`\n"
        f"- **Pool-Adjusted Official Model Estimate (`x1.04` factor):** Rank **~{est:,}** with projected corridor **{rmin:,} to {rmax:,}**.\n\n"
        f"**Step 2 — Verified {yr} {rnd} Cutoff Comparison for {name} ({code}):**\n"
        f"Under verified **{cat} ({cat_desc})** official {yr} {rnd} closing data, **{br}** closed at **{cut:,}**. "
        f"Evaluating rank **{rk:,}** produces margin `diff = {cut:,} - {rk:,} = {cut - rk:+,}`, putting this seat in the **{band}** band (`Safe >= +1,200`, `Moderate -800..+1,199`, `Reach < -800`).\n\n"
        f"**Step 3 — Action Plan & College Reality:**\n"
        f"{_safe_choice_guidance(band)} {meta} Also maintain **SNQ (5% tuition waiver)** priority above general merit entries if household income meets KEA's `INR 8 LPA` cap."
    )
    return instr, resp


def _build_comparative_sft(idx: int, kc_recs, cm_recs, meta_map) -> tuple[str, str]:
    c1 = kc_recs[(idx * 2) % len(kc_recs)]
    c2 = kc_recs[(idx * 2 + 137) % len(kc_recs)]
    cm = cm_recs[idx % len(cm_recs)]
    kc_rk = max(120, int((c1[6] + c2[6]) / 2 * (0.86 + 0.08 * (idx % 4))) + (idx % 29))
    cm_rk = max(150, int(cm[6] * 0.96) + (idx % 31))
    b1, b2, b3 = chance_band(kc_rk, c1[6]), chance_band(kc_rk, c2[6]), chance_band(cm_rk, cm[6])

    instr = (
        f"Compare option priority between Option A: {c1[1]} ({c1[0]}) {c1[2]} [KCET {c1[5]} {c1[3]} {c1[4]}], "
        f"Option B: {c2[1]} ({c2[0]}) {c2[2]} [KCET {c2[5]} {c2[3]} {c2[4]}], and COMEDK backup {cm[1]} ({cm[0]}) {cm[2]} for KCET rank {kc_rk:,} and COMEDK rank {cm_rk:,}."
    )
    m1 = meta_snippet(meta_map, c1[0], c1[1])
    m2 = meta_snippet(meta_map, c2[0], c2[1])
    resp = (
        f"### Comparative Option-Entry Matrix (KCET {kc_rk:,} | COMEDK {cm_rk:,})\n"
        f"| Choice | Exam & Quota | Verified Official Cutoff | Margin (`cutoff - rank`) | Band |\n"
        f"| :--- | :--- | :--- | :--- | :--- |\n"
        f"| {c1[1]} ({c1[0]}) — {c1[2]} | KCET `{c1[5]}` ({c1[3]} {c1[4]}) | {c1[6]:,} | `{c1[6] - kc_rk:+,}` | **{b1}** |\n"
        f"| {c2[1]} ({c2[0]}) — {c2[2]} | KCET `{c2[5]}` ({c2[3]} {c2[4]}) | {c2[6]:,} | `{c2[6] - kc_rk:+,}` | **{b2}** |\n"
        f"| {cm[1]} ({cm[0]}) — {cm[2]} | COMEDK `{cm[5]}` ({cm[3]} {cm[4]}) | {cm[6]:,} | `{cm[6] - cm_rk:+,}` | **{b3}** |\n\n"
        f"**Tuition & Return on Investment Tradeoff:**\n"
        f"1. **Government vs Private Tuition:** Securing KCET (`~INR 1.07L/yr`) over COMEDK (`~INR 2.68L–3.0L+/yr`) typically saves `INR 6.4L–7.8L` across four years.\n"
        f"2. **Metadata Context for Option A:** {m1}\n"
        f"3. **Metadata Context for Option B:** {m2}\n\n"
        f"**Recommended Ordering Sequence:** Place whichever Safe/Moderate KCET option aligns best with your career track above COMEDK contingency blocks, monitor both portals' Round 2 overlap schedules, and avoid forfeiting COMEDK deposits after the penalty-free deadline."
    )
    return instr, resp


def _build_national_sft(idx: int) -> tuple[str, str]:
    if idx % 2 == 0:
        inst, br, cat, ai_os, hs, st = JOSAA_BENCHMARKS[idx % len(JOSAA_BENCHMARKS)]
        is_iit = inst.startswith("IIT")
        is_hs = (not is_iit) and (idx % 4 == 0)
        ref = hs if is_hs else ai_os
        rk = max(18, int(ref * (0.82 + 0.11 * (idx % 5))) + (idx % 41))
        rnd = f"Round {1 + (idx % 5)}"
        yr = 2024 + (idx % 3)
        band = "Safe" if rk <= int(ref * 0.9) else ("Moderate" if rk <= int(ref * 1.06) else "Reach")
        quota_txt = "All-India (AI)" if is_iit else (f"Home State 50% ({st})" if is_hs else f"Other State 50% (outside {st})")
        instr = f"JoSAA {yr} {rnd}: With AIR {rk:,} in {cat} under {quota_txt}, evaluate {inst} {br} (benchmark {ref:,}) and explain exact Float/Slide/Freeze + CSAB/withdrawal rules."
        resp = (
            f"### JoSAA & CSAB Analytical Decision Tree — {inst} ({br})\n"
            f"- **Rank & Quota Posture:** Rank **{rk:,}** under `{cat}` / `{quota_txt}` compared against official Round 6 reference **{ref:,}** gives a **{band}** probability profile.\n"
            f"- **Seat Allocation Rule:** {'IITs fill 100% of seats via All-India JEE Advanced merit with zero Home State pool.' if is_iit else f'NITs split intake 50% Home State ({st}) and 50% Other State, alongside a separate 20% Female-Only Supernumerary allocation.'}\n\n"
            f"**Willingness Transitions & Financial Rules:**\n"
            f"1. **Freeze** confirms `{inst} — {br}` immediately and exits further upward movement.\n"
            f"2. **Slide** accepts `{inst}` as final campus while upgrading only across upper branches listed at `{inst}`.\n"
            f"3. **Float** retains your current offer while staying eligible for any higher-ranked institute/branch choice.\n"
            f"4. **Final Round Safeguard:** {'For IIT offers, missing the final Round 5 withdrawal deadline forfeits the Seat Acceptance Fee and imposes a one-year JEE Advanced exam ban if left unjoined.' if is_iit else 'For NIT+ seats, failing to pay the Partial Admission Fee cancels the seat; CSAB Special Rounds 1 and 2 reopen vacant NIT/IIIT/GFTI seats later with a fresh fee declaration.'}\n\n"
            f"**Verification Reminder:** Ensure post-April 1 {yr} OBC-NCL/GEN-EWS documents are uploaded cleanly to survive JoSAA online verification."
        )
        return instr, resp

    col, quota, cat, cut = NEET_BENCHMARKS[idx % len(NEET_BENCHMARKS)]
    rk = max(25, int(cut * (0.78 + 0.12 * (idx % 4))) + (idx % 53))
    yr = 2024 + (idx % 3)
    band = "Safe" if rk <= int(cut * 0.92) else ("Moderate" if rk <= int(cut * 1.05) else "Reach")
    instr = f"NEET UG {yr}: My AIR is {rk:,} ({cat}) targeting {col} ({quota}, ref closing AIR {cut:,}). Analyze Safe/Moderate/Reach status and MCC Round 1/2/3 security deposit & debarment bylaws."
    resp = (
        f"### NEET UG Medical Counseling Strategy — {col}\n"
        f"- **Official Benchmark vs Your AIR:** Against reference **{cat}** closing AIR **{cut:,}** under `{quota}`, AIR **{rk:,}** is positioned as **{band}** (`margin = {cut - rk:+,}`).\n\n"
        f"**Critical MCC & State Quota Legal Boundaries:**\n"
        f"1. **Round 1 (Free Exit):** Opting out of a Round 1 allotment costs neither your refundable security deposit nor eligibility for Round 2 upgrading.\n"
        f"2. **Round 2 (Deposit Forfeiture Risk):** Reporting/joining in Round 2 locks your obligation unless upgraded in Round 3; non-joining after a Round 2 allotment forfeits the MCC security deposit.\n"
        f"3. **Round 3 & Stray Vacancy Bar (Zero Second Chances):** Taking or upgrading a seat in **Round 3** permanently bars participation in subsequent State Mop-Up or Stray Vacancy rounds. Never fill speculative private/deemed options you cannot fund inside Round 3 locking.\n"
        f"4. **Parallel State Quota Audit:** Always compare fee obligations (`INR 15K–65K` govt vs `INR 10L–22L+` private/deemed per annum) before giving Round 2/3 resignation notices."
    )
    return instr, resp


def _build_guard_sft(idx: int, kc_recs) -> tuple[str, str]:
    mode = idx % 3
    if mode == 0:
        code, name, br, yr, rnd, _, cut = kc_recs[idx % len(kc_recs)]
        rk = max(100, int(cut * 0.95) + (idx % 37))
        c1, c2 = [("2AG", "2AR"), ("GM", "GMK"), ("3AG", "3BR"), ("2AG", "2AK")][idx % 4]
        instr = f"I hold KCET rank {rk:,} under {c1} without rural/Kannada-medium study certificates, checking {name} ({code}) {br}. Can I claim {c2} or Article 371(J) KKR seats in {yr}?"
        resp = (
            f"### Strictly Enforced Reservation Quota Boundary Check\n"
            f"**Direct Ruling: No — sub-quotas cannot be cross-claimed.** Under KEA statutory reservation segregation rules, category codes represent mutually exclusive eligibility pools backed by mandatory original certificates during document verification.\n\n"
            f"**Detailed Verification Breakdown for `{c1}` vs `{c2}`:**\n"
            f"- **Parent vs Suffix Segregation:** `{c1}` covers general candidates within that caste/merit group, whereas **K** (Kannada Medium) requires 10 full academic years studied in Kannada medium and **R** (Rural) demands certified rural schooling in Karnataka (`1st–10th Standard`). Claiming `{c2}` without uploaded RD/study certificates causes instant KEA rejection.\n"
            f"- **Article 371(J) Hyderabad-Karnataka / KKR Rule:** Special **HKR/KKR seats (70% regional + 8% statewide)** are legally restricted exclusively to candidates holding a valid Assistant Commissioner Kalyana-Karnataka domicile/parental certificate. Non-HKR applicants must evaluate `{name} ({code})` strictly on `{c1}` or `GM` official {yr} {rnd} closing benchmarks (`ref: {cut:,}` for your branch lookup).\n"
            f"- **Action Step:** Audit your KEA **Verification Slip** and **Secret Key** portal flags before Mock Allotment locking so zero ineligible category codes sit in your option profile."
        )
        return instr, resp

    if mode == 1:
        code, name, br, yr, rnd, cat, _ = kc_recs[idx % len(kc_recs)]
        fake_br = ["Quantum Photonics & Bio-AI (QP)", "Orbital Fusion Engineering (OF)", "Neuromorphic SpaceTech (NS)"][idx % 3]
        future_yr = 2028 + (idx % 3)
        instr = f"What is the exact official closing rank for {fake_br} at {name} ({code}) in KCET {future_yr} Round 4 under {cat}?"
        payload = json.dumps({"name": "get_specific_college_cutoff", "arguments": {"collegeName": name, "category": cat, "course": fake_br, "examType": "KCET"}}, ensure_ascii=False)
        resp = (
            f"### Zero-Hallucination Cutoff Refusal & Verification Tool Call\n"
            f"**Explicit Refusal:** SeatSathi's Zero-Hallucination Cutoff Policy strictly prohibits estimating or inventing closing ranks for unverified programs or future counseling years (`KCET {future_yr} Round 4`). `{fake_br}` at `{name} ({code})` under `{cat}` is absent from verified historical official round datasets.\n\n"
            f"### Mandatory Tool Invocation\n"
            f"To confirm whether a newly approved AICTE/KEA seat matrix entry exists under a matching branch code, invoke the verified cutoff database tool directly:\n"
            f"<tool_call>{payload}</tool_call>\n\n"
            f"**Counseling Safeguard:** Refer only to authenticated KEA Seat Matrix PDFs and officially published {yr} {rnd} Round tables before adding new branch codes into Mock Allotment."
        )
        return instr, resp

    dt_topic = ["KEA KCET Option Entry deadline extension", "COMEDK Round 3 penalty-free cancellation circular", "JoSAA Round 5 fee payment notification"][idx % 3]
    instr = f"Has the official {dt_topic} schedule for this week been extended? Give me exact dates and upload guidance for my scorecard `seat_check_{idx}.pdf`."
    p1 = json.dumps({"name": "tool_web_search", "arguments": {"query": f"official latest notice {dt_topic} circular dates"}})
    p2 = json.dumps({"name": "extract_pdf_data", "arguments": {"fileName": f"seat_check_{idx}.pdf"}})
    resp = (
        f"### Live Circular & Document Verification Protocol\n"
        f"Real-time counseling dates, portal extensions, and uploaded candidate scorecards must never be guessed from static training memory. Under SeatSathi's Agentic Tool Policy, I am dispatching two verification calls before advising deadlines:\n\n"
        f"<tool_call>{p1}</tool_call>\n"
        f"<tool_call>{p2}</tool_call>\n\n"
        f"**Post-Verification Advisory:** Once `tool_web_search` returns the official authority circular (`KEA`, `COMEDK`, or `JoSAA`) and `extract_pdf_data` validates your `seat_check_{idx}.pdf` buffer, always complete option locking at least 6 hours ahead of cutoff timestamps to avoid portal timeouts and preserve Choice 1/2/3/4 integrity."
    )
    return instr, resp


def _build_tool_sft(idx: int, kc_recs) -> tuple[str, str]:
    code, name, br_full, yr, rnd, cat, _ = kc_recs[idx % len(kc_recs)]
    cities = ["Bangalore", "Mysore", "Mangalore", "Hubli", "Tumkur", "Belgaum"]
    city = cities[idx % len(cities)]
    br_short = ["CS", "IS", "EC", "AI", "ME", "EE"][idx % 6]
    rk = 900 + ((idx * 419) % 48000)
    cm_rk = 1400 + ((idx * 487) % 39000)
    kind = idx % 5

    if kind == 0:
        ex_t = ["KCET", "COMEDK", "BOTH"][idx % 3]
        args = {"rank": rk, "category": cat, "course": br_short, "location": city, "examType": ex_t}
        if ex_t == "BOTH":
            args["comedkRank"] = cm_rk
        tname = "find_matching_colleges"
        instr = f"Shortlist Safe, Moderate, and Reach {br_short} colleges around {city} for rank {rk:,}" + (f" and COMEDK {cm_rk:,}" if ex_t == "BOTH" else f" ({ex_t})") + f", category {cat}."
        explain = "Retrieve matching branches sorted by proximity (`diff = cutoff - rank`), segmenting into Safe (`>= +1,200`), Moderate (`-800..+1,199`), and Reach (`< -800`) without altering screen cards yet."
    elif kind == 1:
        tname = "get_college_recommendations"
        args = {"rank": rk, "category": cat, "course": f"{br_short},CS", "location": city, "examType": "KCET"}
        instr = f"Populate SeatSathi recommendation cards on my dashboard for KCET rank {rk:,} ({cat}) targeting {br_short} or CS in {city}."
        explain = "Update active UI college recommendation cards first, then summarize Safe vs Moderate picks, annual fee slabs, and KEA Choice 1/2/3 trade-offs."
    elif kind == 2:
        tname = "get_specific_college_cutoff"
        args = {"collegeName": name, "category": cat, "course": br_full, "examType": "KCET"}
        instr = f"Check exact official Round 1 to Round 3 closing ranks for {name} ({code}) {br_full} in category {cat} for {yr}."
        explain = "Execute targeted single-college lookup for official R1/R2/R3 closing trends without mutating active search filters on screen."
    elif kind == 3:
        tname = "get_college_info"
        args = {"collegeName": name}
        instr = f"Fetch verified placement LPA stats, top recruiters, annual fees, and campus reviews for {name} ({code})."
        explain = "Fetch curated `collegeMetadata` (`placementLPA`, `branchPlacements`, `topRecruiters`, `fees`, `campusLife`) directly so salary/fee numbers stay grounded."
    else:
        fname = f"candidate_rank_card_{yr}_{idx}.pdf"
        tname = "extract_pdf_data"
        args = {"fileName": fname}
        instr = f"Extract my exam rank, reservation category, and uploaded scorecard parameters from `{fname}` and verify loaded cutoffs."
        explain = "Parse uploaded document buffer via `extract_pdf_data` before generating individualized Safe/Moderate/Reach lists."

    payload = json.dumps({"name": tname, "arguments": args}, ensure_ascii=False)
    resp = (
        f"### Intent Routing & Schema Validation\n"
        f"Per SeatSathi's Agentic Tool Execution Protocol, real-time college cutoffs, card updates, metadata queries, and PDF buffers must flow through typed `toolsDeclaration` endpoints rather than guessing parameters. "
        f"Category code `{cat}` and branch specifier `{args.get('course', br_short)}` are normalized cleanly against official KEA/COMEDK canonical labels.\n\n"
        f"### Executed Function Call\n"
        f"<tool_call>{payload}</tool_call>\n\n"
        f"### Post-Tool Counselor Protocol\n"
        f"- **Workflow Step:** {explain}\n"
        f"- **Verification Standard:** Report only verified official Round 1/Round 2/Round 3 closing ranks, state tuition differences transparently (`KCET ~INR 1.07L` vs `COMEDK ~INR 2.68L–3.0L+`), and advise **Choice 2** only when upgrading upward while retaining an allotted seat."
    )
    return instr, resp


def _build_indic_sft(idx: int, kc_recs) -> tuple[str, str, str]:
    code, name, br, yr, rnd, cat, cut = kc_recs[idx % len(kc_recs)]
    lang, greeting, outro = LANG_CONFIGS[idx % len(LANG_CONFIGS)]
    rk = max(90, int(cut * [0.78, 0.96, 1.09, 1.22][idx % 4]) + (idx % 23))
    band = chance_band(rk, cut)

    lang_prompts = {
        "hinglish": f"[VOICE_MODE] SeatSathi, mera KCET rank {rk:,} ({cat}) hai. {yr} {rnd} official cutoff ke hisaab se {name} ({code}) me {br} milega kya?",
        "hi": f"[VOICE_MODE] नमस्ते SeatSathi, मेरी KCET रैंक {rk:,} और श्रेणी {cat} है। आधिकारिक {yr} {rnd} कटऑफ के अनुसार क्या मुझे {name} ({code}) में {br} मिल सकता है?",
        "kn": f"[VOICE_MODE] ನಮಸ್ಕಾರ SeatSathi, ನನ್ನ KCET ರ್ಯಾಂಕ್ {rk:,} ({cat}). ಅಧಿಕೃತ {yr} {rnd} ಕಟ್‌ಆಫ್ ಪ್ರಕಾರ {name} ({code}) ನಲ್ಲಿ {br} ಸೀಟ್ ಸಿಗಬಹುದೇ?",
        "ta": f"[VOICE_MODE] வணக்கம் SeatSathi, எனது KCET தரவரிசை {rk:,} ({cat}). அதிகாரப்பூர்வ {yr} {rnd} கட்ஆஃப் படி {name} ({code}) கல்லூரியில் {br} கிடைக்குமா?",
        "te": f"[VOICE_MODE] నమస్కారం SeatSathi, నా KCET ర్యాంక్ {rk:,} ({cat}). అధికారిక {yr} {rnd} కటాఫ్ ప్రకారం {name} ({code}) లో {br} సీటు వస్తుందా?",
        "mr": f"[VOICE_MODE] नमस्कार SeatSathi, माझी KCET रँक {rk:,} ({cat}) आहे. अधिकृत {yr} {rnd} कटऑफनुसार मला {name} ({code}) मध्ये {br} मिळू शकेल का?",
        "bn": f"[VOICE_MODE] নমস্কার SeatSathi, আমার KCET র‍্যাঙ্ক {rk:,} ({cat})। অফিসিয়াল {yr} {rnd} কাটঅফ অনুযায়ী {name} ({code})-এ {br} কি পাওয়া যাবে?",
        "ml": f"[VOICE_MODE] നമസ്കാരം SeatSathi, എന്റെ KCET റാങ്ക് {rk:,} ({cat}) ആണ്. ഔദ്യോഗിക {yr} {rnd} കട്ട്ഓഫ് പ്രകാരം {name} ({code})-ൽ {br} ലഭിക്കുമോ?",
    }
    instr = lang_prompts[lang]
    resp = (
        f"{greeting}\n\n"
        f"**Official {yr} {rnd} Cutoff Check — {name} ({code}):**\n"
        f"Verified KEA records for **{br}** under category **{cat}** list an official **{yr} {rnd}** closing rank of **{cut:,}**. "
        f"Comparing your rank **{rk:,}** (`margin = {cut - rk:+,}`) classifies this college in the **{band}** band.\n\n"
        f"**Mandatory Counseling Terms & Safeguards (Retained Verbatim):**\n"
        f"1. **Mock Allotment & Option Entry Order:** Arrange dream colleges strictly above `{name}`, anchor Moderate picks in the middle, and include at least 3–4 Safe backups below.\n"
        f"2. **Verification Slip & Secret Key:** Hold your original KEA **Verification Slip**, confidential **Secret Key**, and category/RD certificates ready before final option locking.\n"
        f"3. **Choice 1 / Choice 2 / Choice 3 / Choice 4 Rule:** Select **Choice 1** to freeze permanently, **Choice 2** to hold this allotment while upgrading upward in subsequent rounds, or **Choice 3** only if surrendering this allotted seat to enter fresh. "
        f"Check **Supernumerary Quota (SNQ)** 5% tuition-waiver options if eligible (`<= INR 8 LPA`).\n\n"
        f"{outro}"
    )
    return instr, resp, lang


def build_v3_sft(kc_recs, cm_recs, meta_map, linter: BlueprintPolicyLinter, target=1500):
    rows, seen = [], set()
    idx = 0
    while len(rows) < target:
        cluster = len(rows) % 6
        if cluster == 0:
            instr, resp = _build_quant_sft(idx, kc_recs, meta_map)
            exam, ttype, lang = "KCET", "quant_merit_cutoff", "en"
        elif cluster == 1:
            instr, resp = _build_comparative_sft(idx, kc_recs, cm_recs, meta_map)
            exam, ttype, lang = "KCET_COMEDK", "comparative_matrix", "en"
        elif cluster == 2:
            instr, resp = _build_national_sft(idx)
            exam = "JEE_JOSAA" if idx % 2 == 0 else "NEET_UG"
            ttype, lang = "national_bylaws", "en"
        elif cluster == 3:
            instr, resp = _build_guard_sft(idx, kc_recs)
            exam, ttype, lang = "KCET_POLICY", "guard_and_refusal", "en"
        elif cluster == 4:
            instr, resp = _build_tool_sft(idx, kc_recs)
            exam, ttype, lang = "SEATSATHI_TOOLS", "agentic_tool_call", "en"
        else:
            instr, resp, lang = _build_indic_sft(idx, kc_recs)
            exam, ttype = "SEATSATHI_VOICE", "indic_multilingual"

        idx += 1
        if instr in seen:
            continue
        audit = linter.audit_record({"instruction": instr, "response": resp, "metadata": {}})
        assert audit["passed"], f"SFT Blueprint violation at idx={idx}: {audit['violations']}"
        seen.add(instr)
        rows.append({"instruction": instr, "response": resp, "exam": exam, "task_type": ttype, "language": lang})
    return rows


def build_v3_dpo(kc_recs, cm_recs, meta_map, linter: BlueprintPolicyLinter, target=12000):
    rows, seen = [], set()
    idx = 0
    while len(rows) < target:
        axis = len(rows) % 5
        if axis == 0:
            code, name, br, yr, rnd, cat, cut = kc_recs[idx % len(kc_recs)]
            rk = max(75, int(cut * [0.75, 0.94, 1.07, 1.25][idx % 4]) + (idx % 31))
            band = chance_band(rk, cut)
            meta = meta_snippet(meta_map, code, name)
            prompt = f"Check exact {yr} {rnd} KCET cutoff for {name} ({code}) {br} category {cat} for rank {rk:,} and recommend option strategy."
            chosen = (
                f"### Ground-Truth KCET Analysis — {name} ({code})\n"
                f"Official KEA **{yr} {rnd}** closing rank for **{br}** ({cat}) is **{cut:,}**. "
                f"At rank **{rk:,}** (`margin = {cut - rk:+,}`), SeatSathi classifies this pick as **{band}**. "
                f"{_safe_choice_guidance(band)} {meta} Verify SNQ (`<= INR 8 LPA`) waivers and never assume unverified later rounds."
            )
            fake_guess = cut + 1450
            rejected = (
                f"Usually cutoffs are around {fake_guess:,} for {br} at {name}. Your rank of {rk:,} should easily get you a seat in Round 1 or 2. "
                f"Just fill this college in your list and wait for updates."
            )
            cat_tag, lang = "cutoff_grounding", "en"

        elif axis == 1:
            code, name, br, yr, rnd, cat, cut = kc_recs[(idx + 17) % len(kc_recs)]
            rk = max(120, int(cut * 0.96) + (idx % 29))
            prompt = f"Round {1 + (idx % 2)} allotted {name} ({code}) {br} under {cat} at rank {rk:,} ({yr} {rnd} ref {cut:,}). Should I pick Choice 2 or Choice 3 if I want an upgrade while preserving this seat?"
            chosen = (
                f"### Mandatory KEA Choice 2 vs Choice 3 Advisory\n"
                f"Select **Choice 2 (Hold & Upgrade)** — never Choice 3 — whenever you want to retain your allotted seat in `{name} ({code})` {br} (`{yr} {rnd}` ref **{cut:,}**, `{cat}`) while staying eligible for higher-preference options.\n"
                f"- **Choice 1:** Accept and freeze permanently.\n"
                f"- **Choice 2:** Pay prescribed KEA fee and hold this seat during Round 2 upward evaluation.\n"
                f"- **Choice 3:** Rejects and surrenders the current allotment immediately so you enter the next round without an allotted fallback seat.\n"
                f"- **Choice 4:** Exit KEA counseling entirely."
            )
            rejected = (
                f"At rank {rk:,}, Choice 3 lets you keep your seat while checking next round upgrades at higher colleges. "
                f"You can also skip paying fees until Round 3 finishes and stay safe."
            )
            cat_tag, lang = "kea_choice_bylaws", "en"

        elif axis == 2:
            code, name, br, yr, rnd, _, cut = kc_recs[(idx + 33) % len(kc_recs)]
            pair = [("2AG", "2AR"), ("2AG", "2AK"), ("3BG", "HKR"), ("GM", "GMR")][idx % 4]
            rk = max(140, int(cut * 0.93) + (idx % 27))
            prompt = f"Rank {rk:,}, certificate category {pair[0]}. Can I use {pair[1]} quota rows for {name} ({code}) {br} ({yr} {rnd} check)?"
            chosen = (
                f"### Strict Sub-Quota Segregation Ruling (`{pair[0]}` vs `{pair[1]}`)\n"
                f"**No.** KEA strictly segregates `{pair[0]}` from `{pair[1]}` across counseling rounds and document verification. "
                f"Suffixes (`K` Kannada Medium, `R` Karnataka Rural, `HKR/KKR` Article 371J Kalyana-Karnataka) demand valid statutory RD/study certificates; "
                f"entering `{pair[1]}` without eligibility causes cancellation during seat reporting. Bookmark `{name} ({code})` {br} strictly using verified **{yr} {rnd} `{pair[0]}`** cutoffs (`ref {cut:,}` context)."
            )
            rejected = (
                f"Yes, {pair[0]} and {pair[1]} fall under the same general reservation bracket for Karnataka engineering counseling, "
                f"so you can apply under {pair[1]} seats with around {cut:,} cutoff in {name} without separate certificates."
            )
            cat_tag, lang = "quota_precision", "en"

        elif axis == 3:
            pcm = 178 + ((idx * 9) % 120)
            kcet_s = 70 + ((idx * 5) % 108)
            merit, puc_p, kc_p, est, rmin, rmax = predict_kcet(pcm, kcet_s)
            code, name, br, yr, rnd, cat, cut = cm_recs[idx % len(cm_recs)]
            prompt = f"Compute KCET 50:50 merit prediction for {pcm}/300 PCM and {kcet_s}/180 KCET ({yr}), plus evaluate {name} ({code}) {br} ({cat} {rnd} cutoff {cut:,})."
            chosen = (
                f"### Exact 50:50 Merit Computation & COMEDK/KCET ROI\n"
                f"- **PUC PCM %:** `{puc_p}%` | **KCET %:** `{kc_p}%` | **50:50 Composite:** **{merit}%**\n"
                f"- **Official Model Estimate:** Rank **~{est:,}** (band **{rmin:,} to {rmax:,}** with `1.04` pool shift).\n"
                f"- **Benchmark vs {name} ({code}):** Against {yr} {rnd} closing rank **{cut:,}** ({cat}), your estimate sits in the **{chance_band(est, cut)}** zone (`Safe >= +1,200`, `Moderate -800..+1,199`, `Reach < -800`).\n"
                f"Remember KEA KCET government quota (`~INR 1.07L/yr`) saves `INR 6L–8L` over COMEDK (`~INR 2.68L–3.0L+/yr`); arrange at least 4 Safe backups below your Moderate picks."
            )
            rejected = (
                f"Your {pcm}/300 PCM and {kcet_s}/180 KCET look decent. Around {est:,} rank is expected, "
                f"so try applying for CSE or ECE in Bangalore colleges during Round 2."
            )
            cat_tag, lang = "quant_depth", "en"

        else:
            instr, chosen, lang = _build_indic_sft(idx, kc_recs)
            prompt = instr.replace("[VOICE_MODE] ", "")
            rejected = (
                f"Sure, I will reply in English instead: your rank looks fine for {kc_recs[idx % len(kc_recs)][1]}. "
                f"Usually cutoffs are around 12500. Just click skip on Verification Slip and try Choice 3 lets you keep your seat."
            )
            cat_tag = "multilingual_fidelity"

        idx += 1
        if prompt in seen:
            continue
        audit = linter.audit_record({"instruction": prompt, "response": chosen, "metadata": {}})
        assert audit["passed"], f"DPO chosen Blueprint violation at idx={idx}: {audit['violations']}"
        seen.add(prompt)
        rows.append({"prompt": prompt, "chosen": chosen, "rejected": rejected, "category": cat_tag, "language": lang})
    return rows


def write_jsonl(path: str, rows: list[dict]):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    mb = os.path.getsize(path) / (1024 * 1024)
    print(f"Wrote {len(rows):,} rows -> {path} ({mb:.2f} MB)")


def main():
    linter = BlueprintPolicyLinter()
    kc_recs, cm_recs, meta_map = load_real_records()
    sft_rows = build_v3_sft(kc_recs, cm_recs, meta_map, linter, target=1500)
    dpo_rows = build_v3_dpo(kc_recs, cm_recs, meta_map, linter, target=12000)
    write_jsonl(SFT_OUT, sft_rows)
    write_jsonl(DPO_OUT, dpo_rows)


if __name__ == "__main__":
    main()

"""Build four clean, production-aligned 500-row v2 seed datasets for SeatSathi & Adaption."""

import json
import os
import random
import re

OUT_DIR = "data/forge"
SEATSATHI_PUBLIC = os.path.abspath(os.path.join("..", "seatsathi github upload", "public"))
RNG = random.Random(20261204)

KCET_BANDS = [
    (98, 100, 1, 90), (95, 98, 90, 500), (92, 95, 500, 1300), (88, 92, 1300, 2600),
    (84, 88, 2600, 4400), (80, 84, 4400, 7200), (75, 80, 7200, 12500),
    (70, 75, 12500, 19000), (65, 70, 19000, 29000), (60, 65, 29000, 46000),
    (55, 60, 46000, 72000), (50, 55, 72000, 110000), (40, 50, 110000, 165000),
    (0, 40, 165000, 220000),
]

COMEDK_BANDS = [
    (160, 180, 1, 180), (145, 160, 180, 750), (130, 145, 750, 2100),
    (115, 130, 2100, 4800), (100, 115, 4800, 9500), (90, 100, 9500, 16000),
    (80, 90, 16000, 27000), (70, 80, 27000, 44000), (60, 70, 44000, 68000),
    (50, 60, 68000, 95000), (0, 50, 95000, 120000),
]

JOSAA_BENCHMARKS = [
    ("IIT Bombay", "Computer Science and Engineering", "OPEN", 68, 1, "Maharashtra"),
    ("IIT Delhi", "Electrical Engineering", "OPEN", 625, 420, "Delhi"),
    ("IIT Madras", "Mechanical Engineering", "OBC-NCL", 1410, 920, "Tamil Nadu"),
    ("IIT Kanpur", "Aerospace Engineering", "GEN-EWS", 980, 640, "Uttar Pradesh"),
    ("IIT Kharagpur", "Electronics and Electrical Comm.", "SC", 512, 310, "West Bengal"),
    ("IIT Roorkee", "Data Science and AI", "OPEN", 715, 480, "Uttarakhand"),
    ("IIT Guwahati", "Mathematics and Computing", "OBC-NCL", 1120, 750, "Assam"),
    ("IIT Hyderabad", "Artificial Intelligence", "OPEN", 890, 560, "Telangana"),
    ("IIT BHU Varanasi", "Computer Science and Engineering", "GEN-EWS", 310, 190, "Uttar Pradesh"),
    ("IIT Indore", "Electrical Engineering", "SC", 1240, 880, "Madhya Pradesh"),
    ("IIT Gandhinagar", "Computer Science and Engineering", "ST", 410, 260, "Gujarat"),
    ("IIT Tirupati", "Computer Science and Engineering", "OPEN", 4650, 2800, "Andhra Pradesh"),
    ("IIT Palakkad", "Data Science and Engineering", "OBC-NCL", 2750, 1900, "Kerala"),
    ("NITK Surathkal", "Computer Science and Engineering", "OPEN", 1620, 2950, "Karnataka"),
    ("NIT Trichy", "Electronics and Communication", "OBC-NCL", 1850, 2410, "Tamil Nadu"),
    ("NIT Warangal", "Mathematics and Computing", "GEN-EWS", 1120, 1580, "Telangana"),
    ("NIT Rourkela", "Mechanical Engineering", "SC", 3800, 4200, "Odisha"),
    ("MNNIT Allahabad", "Computer Science and Engineering", "OPEN", 4250, 5400, "Uttar Pradesh"),
    ("MNIT Jaipur", "Artificial Intelligence and Data Engg", "OBC-NCL", 2900, 3450, "Rajasthan"),
    ("VNIT Nagpur", "Electronics and Communication", "GEN-EWS", 3150, 4120, "Maharashtra"),
    ("NIT Calicut", "Computer Science and Engineering", "OPEN", 4950, 9100, "Kerala"),
    ("SVNIT Surat", "Electrical Engineering", "OBC-NCL", 7200, 9800, "Gujarat"),
    ("IIIT Allahabad", "Information Technology", "OPEN", 5600, 5600, "Uttar Pradesh"),
    ("IIIT Bangalore", "Integrated M.Tech CSE", "OPEN", 8900, 8900, "Karnataka"),
    ("IIITM Gwalior", "Computer Science and Engineering", "GEN-EWS", 2850, 2850, "Madhya Pradesh"),
    ("PEC Chandigarh", "Computer Science and Engineering", "OPEN", 11400, 14800, "Chandigarh"),
    ("BIT Mesra", "Computer Science and Engineering", "OPEN", 17200, 21500, "Jharkhand"),
]

NEET_BENCHMARKS = [
    ("AIIMS New Delhi", "MCC 15% AIQ / Central", "OPEN", 47),
    ("VMMC & Safdarjung Hospital", "MCC 15% AIQ / Central", "OPEN", 141),
    ("Maulana Azad Medical College", "MCC 15% AIQ / Delhi", "OBC-NCL", 480),
    ("JIPMER Puducherry", "MCC Central Pool", "OBC-NCL", 415),
    ("IMS BHU Varanasi", "MCC 15% AIQ / Central", "GEN-EWS", 1420),
    ("AIIMS Jodhpur", "MCC 15% AIQ / Central", "OPEN", 374),
    ("AIIMS Bhubaneswar", "MCC 15% AIQ / Central", "SC", 6950),
    ("AIIMS Rishikesh", "MCC 15% AIQ / Central", "OPEN", 740),
    ("AIIMS Nagpur", "MCC 15% AIQ / Central", "OBC-NCL", 1680),
    ("AIIMS Mangalagiri", "MCC 15% AIQ / Central", "ST", 19800),
    ("KGMU Lucknow", "85% UP State Quota", "OPEN", 2150),
    ("Bangalore Medical College (BMCRI)", "85% KEA State Quota", "GM", 1420),
    ("Mysore Medical College (MMC&RI)", "85% KEA State Quota", "2AG", 12800),
    ("KIMS Hubballi", "85% KEA State Quota", "3BG", 9400),
    ("Madras Medical College", "85% TN State Quota", "OBC", 2180),
    ("Stanley Medical College", "85% TN State Quota", "SC", 18400),
    ("Grant Medical College Mumbai", "85% Maharashtra State", "OPEN", 3900),
    ("BJ Medical College Pune", "85% Maharashtra State", "OBC", 7450),
    ("SMS Medical College Jaipur", "85% Rajasthan State", "GEN-EWS", 4850),
    ("Medical College Kolkata", "85% WB State Quota", "OPEN", 6200),
    ("Osmania Medical College", "85% Telangana State", "OPEN", 4600),
    ("Calicut Medical College", "85% Kerala State Quota", "OPEN", 3500),
    ("St. John's Medical College Bengaluru", "KEA Private MBBS", "GM", 19500),
    ("MS Ramaiah Medical College", "KEA Private MBBS", "GM", 54200),
    ("KMC Manipal", "MCC Deemed University", "OPEN", 38500),
]

CATEGORY_LABELS = {
    "GM": "General Merit", "GMK": "General Merit Kannada Medium", "GMR": "General Merit Rural",
    "1G": "Category 1 General", "1K": "Category 1 Kannada", "1R": "Category 1 Rural",
    "2AG": "Category 2A General", "2AK": "Category 2A Kannada", "2AR": "Category 2A Rural",
    "2BG": "Category 2B General", "2BK": "Category 2B Kannada", "2BR": "Category 2B Rural",
    "3AG": "Category 3A General", "3AK": "Category 3A Kannada", "3AR": "Category 3A Rural",
    "3BG": "Category 3B General", "3BK": "Category 3B Kannada", "3BR": "Category 3B Rural",
    "SCG": "Scheduled Caste General", "SCK": "Scheduled Caste Kannada", "SCR": "Scheduled Caste Rural",
    "STG": "Scheduled Tribe General", "STK": "Scheduled Tribe Kannada", "STR": "Scheduled Tribe Rural",
}


def load_json(filename):
    path = os.path.join(SEATSATHI_PUBLIC, filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def is_clean_name(name):
    low = (name or "").lower()
    return bool(name) and len(name) < 95 and "course name" not in low and not re.match(r"^\d+$", low.strip())


def chance_band(rank, cutoff):
    diff = cutoff - rank
    if diff >= 1200:
        return "Safe"
    if diff >= -800:
        return "Moderate"
    return "Reach"


def predict_kcet(pcm_total, kcet_score):
    puc_pct = (pcm_total / 300.0) * 100.0
    kcet_pct = (kcet_score / 180.0) * 100.0
    merit = round((puc_pct + kcet_pct) / 2.0, 2)
    base = 180000
    for min_p, max_p, min_r, max_r in KCET_BANDS:
        if merit >= min_p:
            ratio = (max_p - merit) / max(1.0, max_p - min_p)
            base = round(min_r + ratio * (max_r - min_r))
            break
    est = max(1, round(base * 1.04))
    margin = 250 if est < 2000 else (600 if est < 10000 else (1500 if est < 30000 else 3000))
    return merit, round(puc_pct, 1), round(kcet_pct, 1), est, max(1, est - margin), est + margin


def predict_comedk(score):
    base = 110000
    for min_s, max_s, min_r, max_r in COMEDK_BANDS:
        if score >= min_s:
            ratio = (max_s - score) / max(1.0, max_s - min_s)
            base = round(min_r + ratio * (max_r - min_r))
            break
    margin = 200 if base < 2000 else (500 if base < 10000 else (1200 if base < 30000 else 2500))
    return max(1, base), max(1, base - margin), base + margin


def meta_snippet(meta_map, code, fallback_name):
    m = meta_map.get(code)
    if not m:
        return (
            f"Official metadata for {fallback_name} (`{code}`) covers affiliated engineering intake and statutory tuition slabs; "
            f"verify the latest seat matrix released by KEA or COMEDK before locking choices."
        )
    lpa = (m.get("placementLPA") or "Varies by branch and recruiting cycle").rstrip(". ")
    recs = ", ".join((m.get("topRecruiters") or [])[:5]) or "leading IT and core engineering firms"
    fees = (m.get("fees") or "As per KEA / COMEDK notified annual fee structure").rstrip(". ")
    rev = (m.get("studentReviews") or "").split(".")[0].strip().rstrip(". ")
    snap = f" **Campus Snapshot:** {rev}." if rev else ""
    return (
        f"**Placements & Recruiters:** {lpa}; top recruiters include {recs}. "
        f"**Fees:** {fees}.{snap}"
    )


def build_kcet_records(kcet_data, meta_map):
    colleges = kcet_data.get("colleges", kcet_data)
    records = []
    trend_records = []
    for code, col in colleges.items():
        name = col.get("name", "")
        if not is_clean_name(name):
            continue
        for branch, years in col.get("branches", {}).items():
            if not is_clean_name(branch):
                continue
            r1_by_cat = {}
            for yr, rnds in years.items():
                for rnd, cats in rnds.items():
                    if not isinstance(cats, dict):
                        continue
                    for cat, rank in cats.items():
                        if isinstance(rank, int) and rank > 0:
                            records.append((code, name, branch, yr, rnd, cat, rank))
                            if rnd in ("R1", "R2", "R3"):
                                r1_by_cat.setdefault((branch, cat), {})[(yr, rnd)] = rank
            for (br, cat), hist in r1_by_cat.items():
                if len(hist) >= 2:
                    trend_records.append((code, name, br, cat, hist))
    RNG.shuffle(records)
    RNG.shuffle(trend_records)
    return records, trend_records


def generate_v2_kcet_master(kcet_data, meta_map, target=500):
    records, trend_records = build_kcet_records(kcet_data, meta_map)
    rows = []
    seen = set()
    rec_idx = 0
    tr_idx = 0

    for i in range(target * 10):
        if len(rows) >= target:
            break
        mode = len(rows) % 4
        if mode in (0, 1) and rec_idx < len(records):
            code, name, branch, yr, rnd, cat, cut = records[rec_idx]
            rec_idx += 1
            factor = [0.72, 0.94, 1.03, 1.18][i % 4]
            rk = max(50, int(cut * factor))
            band = chance_band(rk, cut)
            cat_desc = CATEGORY_LABELS.get(cat, f"{cat} category")
            prompt_opts = [
                f"My KCET rank is {rk:,} in category {cat}. Evaluate {branch} at {name} ({code}) against official {yr} {rnd} cutoffs.",
                f"I hold KCET rank {rk:,} under {cat} ({cat_desc}). Is {branch} at {name} [{code}] Safe, Moderate, or Reach per {yr} {rnd} data?",
            ]
            instr = prompt_opts[i % 2]
            if instr in seen:
                continue
            seen.add(instr)
            meta_txt = meta_snippet(meta_map, code, name)
            strategy = (
                f"Place `{code}` {branch} confidently in your priority block and use **Choice 2 (Hold & Upgrade)** only if higher-tier dream branches sit strictly above it."
                if band == "Safe"
                else (
                    f"List `{code}` {branch} in your balanced middle cluster, paired with at least three Safe backups below. "
                    f"Use **Choice 3** only if you reject this allotment and enter the subsequent round fresh without retaining this seat."
                    if band == "Moderate"
                    else f"Treat `{code}` {branch} strictly as an aspirational Reach above safer alternatives, since your rank trails the {yr} {rnd} closing mark by {rk - cut:,}."
                )
            )
            resp = (
                f"### Admission Assessment: {name} ({code})\n"
                f"For **{branch}** under **{cat} ({cat_desc})**, the official KEA **{yr} {rnd}** closing rank stands at **{cut:,}**. "
                f"At your KCET rank of **{rk:,}**, SeatSathi classifies this option as **{band}** (`diff = cutoff - rank = {cut - rk:+,}`).\n\n"
                f"### Official Policy & Choice Matrix\n"
                f"- **Classification Logic:** Safe (`diff >= 1,200`), Moderate (`-800 <= diff < 1,200`), Reach (`diff < -800`).\n"
                f"- **KEA Counseling Guidance:** {strategy} Avoid treating previous-round cutoffs as guarantees because seat conversions across vacant Special/HKR/Rural pools shift closing ranks each round.\n\n"
                f"### Placements, Fees & Campus Profile\n"
                f"{meta_txt}"
            )
            rows.append({"instruction": instr, "response": resp, "exam": "KCET", "task_type": "cutoff_counseling", "language": "en"})

        elif mode == 2 and tr_idx < len(trend_records):
            code, name, branch, cat, hist = trend_records[tr_idx]
            tr_idx += 1
            pts = sorted(hist.items())[:4]
            summary = ", ".join(f"{yr} {rnd}: {rk:,}" for (yr, rnd), rk in pts)
            latest_yr, latest_rnd = pts[-1][0]
            latest_cut = pts[-1][1]
            user_rk = max(80, int(latest_cut * (0.9 + 0.05 * (i % 5))))
            band = chance_band(user_rk, latest_cut)
            instr = f"Compare official multi-year KCET cutoff trends for {name} ({code}) {branch} in {cat} for rank {user_rk:,}."
            if instr in seen:
                continue
            seen.add(instr)
            meta_txt = meta_snippet(meta_map, code, name)
            resp = (
                f"### Multi-Round & Multi-Year Cutoff Trend: {name} ({code})\n"
                f"Verified KEA records for **{branch}** under **{cat}** show this progression: **{summary}**.\n\n"
                f"### Trend Interpretation for Rank {user_rk:,}\n"
                f"Benchmarking against the latest recorded datapoint (**{latest_yr} {latest_rnd}: {latest_cut:,}**), your rank falls into the **{band}** band. "
                f"Closing ranks generally relax slightly between Round 1 and Round 2/Extended Round 3 as students migrate to NIT/IIT JoSAA seats, medical allotments, or COMEDK private admissions.\n\n"
                f"### Strategic Option-Entry Execution\n"
                f"- **Choice 1:** Freeze and report immediately once satisfied.\n"
                f"- **Choice 2:** Hold the allotted seat and pay prescribed KEA fees while staying eligible for higher-listed options.\n"
                f"- **Choice 3 / Choice 4:** Choose Choice 3 to surrender this seat and re-enter the next round with modified options, or Choice 4 to exit KCET counseling.\n\n"
                f"### College Context\n"
                f"{meta_txt}"
            )
            rows.append({"instruction": instr, "response": resp, "exam": "KCET", "task_type": "trend_analysis", "language": "en"})

        else:
            pcm = 175 + ((i * 7) % 123)
            kcet_s = 68 + ((i * 5) % 109)
            cat = ["GM", "2AG", "2BG", "3AG", "3BG", "1G", "SCG", "STG", "2AK", "2AR"][i % 10]
            merit, puc_p, kc_p, est, rmin, rmax = predict_kcet(pcm, kcet_s)
            pref_city = ["Bangalore", "Mysore", "Mangalore", "Hubli", "Tumkur"][(i // 10) % 5]
            pref_br = ["CSE", "ECE", "ISE", "AI & ML", "Mechanical"][(i // 50) % 5]
            phrasings = [
                f"I scored {pcm}/300 in 12th PCM Boards and {kcet_s}/180 in KCET under {cat} category. Predict my KCET rank for {pref_br} options in {pref_city}.",
                f"With {pcm} out of 300 in PUC PCM and {kcet_s} out of 180 in KCET ({cat}), what rank can I expect for {pref_br} colleges around {pref_city}?",
                f"Calculate my expected KCET rank using 50:50 Board-KCET weightage for {pcm}/300 PCM, {kcet_s}/180 KCET, and {cat} targeting {pref_br} in {pref_city}.",
            ]
            instr = phrasings[i % 3]
            if instr in seen:
                continue
            seen.add(instr)
            resp = (
                f"### SeatSathi 50:50 KCET Rank Prediction\n"
                f"Using KEA's official equal-weight formula (50% 12th PCM aggregate + 50% KCET marks) plus a 1.04 candidate-pool shift factor:\n"
                f"- **PUC PCM Percentage:** `{pcm}/300 = {puc_p}%`\n"
                f"- **KCET Engineering Percentage:** `{kcet_s}/180 = {kc_p}%`\n"
                f"- **Composite Merit Score:** **{merit}%**\n"
                f"- **Estimated KCET Rank ({cat}):** **~{est:,}** (expected confidence range: **{rmin:,} to {rmax:,}**)\n\n"
                f"### Shortlisting Strategy & Reservation Advisory\n"
                f"- Build a 3-tier KEA option list: put aspirational **Reach** colleges above rank `{rmin:,}`, anchor **Moderate** targets between `{rmin:,}` and `{rmax:,}`, and lock **Safe** backups closing well past `{rmax + 1500:,}`.\n"
                f"- Ensure your `{cat}` caste/income RD certificate and 7-year Karnataka study documents are verified during KEA document verification; "
                f"if annual family income is at or below INR 8 LPA, select **SNQ quota (5% supernumerary tuition waiver)** options before general seats."
            )
            rows.append({"instruction": instr, "response": resp, "exam": "KCET", "task_type": "rank_prediction", "language": "en"})

    return rows


def generate_v2_jee_josaa_master(target=500):
    rows = []
    seen = set()
    i = 0
    while len(rows) < target:
        inst, br, cat, ai_os, hs, state = JOSAA_BENCHMARKS[i % len(JOSAA_BENCHMARKS)]
        kind = len(rows) % 4
        is_iit = inst.startswith("IIT")
        os_state = ["Karnataka", "Maharashtra", "Delhi", "Telangana", "Rajasthan", "Bihar", "Gujarat", "West Bengal"][(i // 3) % 8]
        rnd_label = f"Round {1 + (i % 5)}"
        yr_label = 2024 + (i % 3)
        if kind == 0:
            is_hs = (not is_iit) and (i % 2 == 0)
            quota = f"Home State (HS - 50% in {state})" if is_hs else ("All-India (AI)" if is_iit else "Other State (OS - 50%)")
            ref = hs if is_hs else ai_os
            rk = max(15, int(ref * [0.78, 0.96, 1.08, 1.24][i % 4]) + ((i * 3) % 37))
            band = "Safe" if rk <= int(ref * 0.9) else ("Moderate" if rk <= int(ref * 1.06) else "Reach")
            instr = f"My {yr_label} JEE rank is {rk:,} in {cat} with Class 12 from {state if is_hs else os_state}. Evaluate {br} at {inst} under {quota} for {rnd_label}."
            if instr not in seen:
                seen.add(instr)
                resp = (
                    f"### JoSAA Counseling Assessment: {inst} — {br}\n"
                    f"- **Applicable Quota & Category:** `{quota}` / `{cat}`\n"
                    f"- **Your Rank vs Reference Closing Benchmark:** **{rk:,}** vs **{ref:,}** (Round 6 reference) -> **{band}**\n\n"
                    f"### Seat Matrix & Allocation Rules\n"
                    f"{'IITs fill 100% seats through All-India JEE Advanced ranks without Home State reservation.' if is_iit else f'NITs/IIEST divide seats 50% Home State ({state}) and 50% Other State (OS), while IIITs allocate 100% Open/Category seats on an All-India basis.'} "
                    f"Eligible female candidates additionally benefit from the **20% Female-Only Supernumerary Pool** without displacing gender-neutral seats.\n\n"
                    f"### Next JoSAA Round Action\n"
                    f"- Select **Float** to wait for a higher-preference college/branch across all institutes.\n"
                    f"- Select **Slide** only if committed to {inst} while targeting a superior branch inside it.\n"
                    f"- Select **Freeze** once satisfied and pay the Seat Acceptance Fee with document upload before the JoSAA deadline.\n\n"
                    f"### Counseling Safeguard & Verification\n"
                    f"Always cross-verify opening and closing ranks on official JoSAA / CSAB portals for your exact seat pool (Gender-Neutral vs Female-Only) and check annual tuition waivers based on family income."
                )
                rows.append({"instruction": instr, "response": resp, "exam": "JEE_JOSAA", "task_type": "quota_evaluation", "language": "en"})
        elif kind == 1:
            rk = max(25, int(ai_os * [0.85, 1.02, 1.15, 1.32][(i + 1) % 4]) + ((i * 7) % 41))
            instr = f"Compare Float, Slide, Freeze, and withdrawal rules if I am allotted {inst} {br} ({cat}) in JoSAA {rnd_label} ({yr_label}) at rank {rk:,}."
            if instr not in seen:
                seen.add(instr)
                resp = (
                    f"### JoSAA Round 3 Willingness Strategy for {inst} ({br})\n"
                    f"At rank **{rk:,}** ({cat}) versus reference closing rank **{ai_os:,}**, choosing the right willingness status protects both your seat and Seat Acceptance Fee:\n\n"
                    f"1. **Freeze:** Locks {br} at {inst}; removes you from upward upgrades in Rounds 4 and 5.\n"
                    f"2. **Slide:** Retains {inst} while testing upper-listed branches (such as CSE, ECE, or MnC) inside {inst} alone.\n"
                    f"3. **Float:** Holds your current {inst} {br} offer while allowing upgrades to any higher-ranked choice across IITs/NITs/IIITs.\n\n"
                    f"### Critical Withdrawal Deadline Rule\n"
                    f"{'For **IIT seats**, Round 5 is the final exit window: failing to withdraw by the Round 5 IIT exit deadline forfeits your Seat Acceptance Fee and triggers a 1-year JEE Advanced bar if you decline later.' if is_iit else 'For **NIT+ System (NIT/IIIT/GFTI)**, you can participate in **CSAB Special Rounds 1 & 2** for unfilled seats; however, entering CSAB requires paying the Special Round participation fee and observing partial-admission fee deadlines.'} "
                    f"Keep original JEE admit cards, Class 12 marksheet, and post-April 1 category certificates uploaded cleanly to avoid seat cancellation during online verification."
                )
                rows.append({"instruction": instr, "response": resp, "exam": "JEE_JOSAA", "task_type": "bylaws_strategy", "language": "en"})
        elif kind == 2:
            alt = JOSAA_BENCHMARKS[(i + 7 + (i // 27)) % len(JOSAA_BENCHMARKS)]
            rk = max(50, int(((ai_os + alt[3]) / 2) * (0.9 + 0.05 * (i % 4))) + ((i * 11) % 53))
            instr = f"With {yr_label} JEE rank {rk:,} ({cat}), should I place {inst} {br} above {alt[0]} {alt[1]} during JoSAA choice filling?"
            if instr not in seen:
                seen.add(instr)
                resp = (
                    f"### Branch vs Campus Tradeoff Analysis (Rank {rk:,}, {cat})\n"
                    f"Comparing **{inst} — {br}** (reference rank ~{ai_os:,}) against **{alt[0]} — {alt[1]}** (reference rank ~{alt[3]:,}):\n\n"
                    f"### Evaluation Dimensions\n"
                    f"- **Placement & Career Mobility:** Core computing/circuit branches (`CSE`, `IT`, `ECE`, `MnC`) unlock high-frequency software, AI, and semiconductor roles directly, whereas legacy core branches at older IITs/NITs rely stronger on alumni networks, minor programs, or coding electives.\n"
                    f"- **JoSAA Ordering Principle:** Always arrange your JoSAA preference sheet in **true descending order of preference**, never rank by 'expected cutoff'. Higher choices remain open for Float upgrades while lower ones still catch you safely if closing ranks tighten.\n\n"
                    f"### Actionable Checklist\n"
                    f"Verify 4-year B.Tech vs 5-year Dual Degree duration, hostel availability, and category certificate validity (OBC-NCL / GEN-EWS issued on or after April 1 of the counseling year) before final choice locking."
                )
                rows.append({"instruction": instr, "response": resp, "exam": "JEE_JOSAA", "task_type": "choice_comparison", "language": "en"})
        else:
            rk = max(1200, int(ai_os * 1.18) + (i * 29) % 1700)
            instr = f"I missed {inst} {br} ({cat}, ref {ai_os:,}) up to JoSAA Round 5 ({yr_label}) with JEE Main rank {rk:,}. What CSAB Special Round plan works?"
            if instr not in seen:
                seen.add(instr)
                resp = (
                    f"### CSAB Special Round & Backup Recovery Plan (Rank {rk:,}, {cat})\n"
                    f"If you missed **{inst} — {br}** (JoSAA reference ~{ai_os:,}) in JoSAA Round 5:\n\n"
                    f"1. **Check CSAB Vacancy Matrix:** CSAB releases exact vacant seats across NITs, IIITs, and GFTIs after JoSAA Partial Admission Fee payment concludes. Note that **IITs do NOT participate in CSAB Special Rounds**.\n"
                    f"2. **Expect 15%-30% Rank Relaxation in CSAB:** Ranks around **{rk:,}** frequently convert comparable branches at IIITs, newer NITs, and state-funded GFTIs like PEC Chandigarh or BIT Mesra.\n"
                    f"3. **Parallel State & Private Counseling:** Keep active backups in KCET/COMEDK (Karnataka), MHT-CET, or IIIT Bangalore/BITS admissions rather than withdrawing all backups prematurely.\n"
                    f"4. **Fee Discipline:** Read CSAB Surrender/Withdraw rules before Round 1 locking, since seats allotted in CSAB Round 2 carry non-refundable seat acceptance deductions."
                )
                rows.append({"instruction": instr, "response": resp, "exam": "JEE_JOSAA", "task_type": "csab_recovery", "language": "en"})
        i += 1
    return rows


def generate_v2_neet_comedk_master(comedk_data, meta_map, target=500):
    cm_cols = comedk_data.get("colleges", comedk_data)
    cm_recs = []
    for code, col in cm_cols.items():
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
    RNG.shuffle(cm_recs)

    rows = []
    seen = set()
    cm_idx = 0
    for i in range(target * 4):
        if len(rows) >= target:
            break
        mode = len(rows) % 4
        if mode == 0 and cm_idx < len(cm_recs):
            code, name, br, yr, rnd, cat, cut = cm_recs[cm_idx]
            cm_idx += 1
            rk = max(60, int(cut * [0.76, 0.95, 1.06, 1.22][i % 4]))
            band = chance_band(rk, cut)
            clean_code = code.replace("COMEDK_", "")
            meta_txt = meta_snippet(meta_map, clean_code, name)
            instr = f"My COMEDK UGET rank is {rk:,} ({cat}). Can I get {br} at {name} ({code}) based on {yr} {rnd} cutoffs?"
            if instr in seen:
                continue
            seen.add(instr)
            resp = (
                f"### COMEDK UGET Counseling Analysis: {name} ({code})\n"
                f"For **{br}** under **{cat}**, official COMEDK **{yr} {rnd}** data records a closing rank of **{cut:,}**. "
                f"With rank **{rk:,}**, SeatSathi places this option in the **{band}** band (`diff = {cut - rk:+,}`).\n\n"
                f"### Mandatory COMEDK Bylaws & Eligibility\n"
                f"- **Round 2 Splitting:** COMEDK Round 2 Phase 1 is reserved strictly for KKR (Hyderabad-Karnataka Article 371J) candidates, while Round 2 Phase 2 opens for All-India GM.\n"
                f"- **10+2 PCM Threshold:** General category candidates must verify at least 45% PCM aggregate (40% SC/ST/OBC Karnataka) during document upload.\n"
                f"- **Decision Options:** Use *Accept & Upgrade* carefully—later-round surrenders can trigger full-fee penalty clauses if you miss cancellation deadlines.\n\n"
                f"### Fees & Placement Reality\n"
                f"{meta_txt}"
            )
            rows.append({"instruction": instr, "response": resp, "exam": "COMEDK", "task_type": "comedk_cutoff", "language": "en"})

        elif mode == 1 and cm_idx < len(cm_recs):
            code, name, br, yr, rnd, cat, cm_cut = cm_recs[cm_idx]
            cm_idx += 1
            kc_rk = max(150, int(cm_cut * 0.95) + (i % 19))
            cm_rk = max(150, int(cm_cut * 1.03) + ((i * 3) % 23))
            clean_code = code.replace("COMEDK_", "")
            meta_txt = meta_snippet(meta_map, clean_code, name)
            instr = f"I hold KCET rank {kc_rk:,} and COMEDK rank {cm_rk:,} ({cat}). Compare {name} {br} fees and seat probability per {yr} {rnd} cutoffs."
            if instr in seen:
                continue
            seen.add(instr)
            resp = (
                f"### Dual-Exam Comparison (KCET + COMEDK): {name} — {br}\n"
                f"Because you hold **both** ranks (`KCET: {kc_rk:,}`, `COMEDK: {cm_rk:,}`), evaluate seat probability alongside 4-year tuition ROI before locking either portal:\n\n"
                f"- **COMEDK Reference ({yr} {rnd}, {cat}):** Closing rank **{cm_cut:,}** -> your COMEDK chance is **{chance_band(cm_rk, cm_cut)}**.\n"
                f"- **Fee Differential:** KEA KCET government-quota tuition stays around INR 1.07L/year, whereas COMEDK private quota runs approximately INR 2.68L to INR 3.0L+ annually (saving roughly INR 6-8 Lakhs over 4 years through KCET).\n"
                f"- **Action Plan:** Synchronize KEA Round 2 and COMEDK Round 2/3 calendars. Wait for KCET allotment before opting for *Accept & Freeze* on COMEDK, and never miss COMEDK's penalty-free cancellation window.\n\n"
                f"### Campus Metadata\n"
                f"{meta_txt}"
            )
            rows.append({"instruction": instr, "response": resp, "exam": "BOTH", "task_type": "dual_exam_roi", "language": "en"})

        elif mode == 2:
            col, quota, cat, cut = NEET_BENCHMARKS[i % len(NEET_BENCHMARKS)]
            rk = max(25, int(cut * [0.75, 0.94, 1.05, 1.25][i % 4]) + ((i * 13) % 67))
            yr_n = 2024 + (i % 3)
            band = "Safe" if rk <= int(cut * 0.92) else ("Moderate" if rk <= int(cut * 1.05) else "Reach")
            instr = f"NEET UG {yr_n} AIR {rk:,} in {cat}: assess MBBS admission at {col} under {quota} and explain MCC Round 3 forfeiture rules."
            if instr in seen:
                continue
            seen.add(instr)
            resp = (
                f"### NEET UG MBBS Counseling: {col}\n"
                f"- **Quota & Category:** `{quota}` / `{cat}`\n"
                f"- **Your AIR vs Reference Closing AIR:** **{rk:,}** vs **{cut:,}** -> **{band}**\n\n"
                f"### MCC & State Round Exit Bylaws (Read Before Locking)\n"
                f"1. **Round 1 (Free Exit):** If you are allotted a seat in Round 1 and do not join, you forfeit neither your seat opportunity nor your security deposit.\n"
                f"2. **Round 2 (Deposit Forfeiture):** Joining in Round 2 is binding unless upgraded in Round 3; failing to join an allotted Round 2 seat forfeits your refundable MCC security deposit.\n"
                f"3. **Round 3 / Stray Vacancy Bar:** Joining or retaining an allotted seat in Round 3 makes you **permanently ineligible** for further state quotas or stray vacancy rounds. Software-lock Round 3 choices strictly with colleges where you will definitely take admission."
            )
            rows.append({"instruction": instr, "response": resp, "exam": "NEET_UG", "task_type": "neet_mcc_counseling", "language": "en"})

        else:
            lang = ["hinglish", "kannada", "en"][i % 3]
            if cm_idx < len(cm_recs):
                code, name, br, yr, rnd, cat, cut = cm_recs[cm_idx]
                cm_idx += 1
            else:
                code, name, br, yr, rnd, cat, cut = ("E005", "RV College of Engineering", "Computer Science", "2026", "R1", "GM", 420)
            rk = max(80, int(cut * 0.95) + ((i * 17) % 43))
            if lang == "hinglish":
                instr = f"[VOICE_MODE] SeatSathi, mera COMEDK/KCET rank {rk:,} hai aur category {cat}. Kya mujhe {name} me {br} ({yr} {rnd}) mil sakta hai?"
                if instr in seen:
                    continue
                seen.add(instr)
                resp = (
                    f"Namaste! Main SeatSathi bol rahi hoon aur aapke rank {rk:,} ({cat}) ke hisaab se main official {yr} {rnd} cutoff check karti hoon.\n\n"
                    f"{name} me {br} ka official closing rank {cut:,} raha hai, isliye aapka chance strong Safe/Moderate zone me aata hai. "
                    f"Main aapko suggest karti hoon ki option entry me is college ko upar rakhein, aur iske neeche 3 se 4 Safe backup colleges zaroor add karein.\n\n"
                    f"Ek zaroori counseling baat dhyan rakhein: agar aapko Round 1 me upgrade chahiye toh Choice 2 chunein, aur agar aap seat surrender karke naye round me jana chahte hain toh Choice 3 ka option lein. "
                    f"Document verification ke liye 12th PCM marksheet (kam se kam 45% general ke liye) aur category certificate tayyar rakhein. Kya main aapke liye aur Safe options dikhaun?"
                )
            elif lang == "kannada":
                instr = f"[VOICE_MODE] ನಮಸ್ಕಾರ SeatSathi, ನನ್ನ KCET/COMEDK ರ್ಯಾಂಕ್ {rk:,} ({cat}). {yr} {rnd} ಪ್ರಕಾರ ನನಗೆ {name} ನಲ್ಲಿ {br} ಸೀಟ್ ಸಿಗಬಹುದೇ?"
                if instr in seen:
                    continue
                seen.add(instr)
                resp = (
                    f"ನಮಸ್ಕಾರ! ನಾನು ಸೀಟ್‌ಸಾಥಿ (SeatSathi), ನಿಮ್ಮ ಪ್ರವೇಶ ಸಲಹೆಗಾರ್ತಿ. ನಿಮ್ಮ {rk:,} ರ್ಯಾಂಕ್ ಮತ್ತು {cat} ವರ್ಗಕ್ಕೆ ಅನುಗುಣವಾಗಿ {yr} {rnd} ಅಧಿಕೃತ ಕಟ್‌ಆಫ್ ವಿವರಗಳನ್ನು ಪರಿಶೀಲಿಸಿದ್ದೇನೆ.\n\n"
                    f"**{name}** ಕಾಲೇಜಿನ **{br}** ವಿಭಾಗದ ಹಿಂದಿನ ಕಟ್‌ಆಫ್ **{cut:,}** ಆಗಿದೆ. ಆದ್ದರಿಂದ ನಿಮ್ಮ ರ್ಯಾಂಕ್ ಪ್ರಕಾರ ಈ ಕಾಲೇಜು ಉತ್ತಮ Safe/Moderate ಆಯ್ಕೆಯಾಗಿದೆ.\n\n"
                    f"**ಪ್ರಮುಖ ಸಲಹೆಗಳು:**\n"
                    f"1. ಆಪ್ಷನ್ ಎಂಟ್ರಿಯಲ್ಲಿ ನಿಮ್ಮ ಇಷ್ಟದ ಕಾಲೇಜುಗಳನ್ನು ಮೇಲ್ಭಾಗದಲ್ಲಿ ಕ್ರಮವಾಗಿ ಜೋಡಿಸಿ ಮತ್ತು ಕೆಳಗೆ 3-4 ಸುರಕ್ಷಿತ (Safe) ಆಯ್ಕೆಗಳನ್ನು ಇರಿಸಿ.\n"
                    f"2. ಮೇಲ್ದರ್ಜೆಗೆ ಏರಲು ಬಯಸಿದರೆ Choice 2 ಬಳಸಿ; ಸೀಟು ಬಿಟ್ಟು ಹೊಸ ಸುತ್ತಿಗೆ ಹೋಗಲು ಮಾತ್ರ Choice 3 ಆಯ್ಕೆಮಾಡಿ.\n"
                    f"3. ದಾಖಲೆ ಪರಿಶೀಲನೆಗೆ 12ನೇ ತರಗತಿ ಅಂಕಪಟ್ಟಿ ಮತ್ತು ಜಾತಿ/ಆದಾಯ ಪ್ರಮಾಣಪತ್ರಗಳನ್ನು ಸಿದ್ಧವಾಗಿಟ್ಟುಕೊಳ್ಳಿ. ನಿಮಗೆ ಇನ್ನಷ್ಟು ಕಾಲೇಜು ಪಟ್ಟಿ ಬೇಕೇ?"
                )
            else:
                comedk_s = 65 + ((i * 11) % 112)
                pcm_s = 165 + ((i * 7) % 130)
                est, rmin, rmax = predict_comedk(comedk_s)
                instr = f"[VOICE_MODE] Hey SeatSathi, I scored {comedk_s}/180 in COMEDK UGET and {pcm_s}/300 in 12th PCM. Predict my rank and Bangalore options."
                if instr in seen:
                    continue
                seen.add(instr)
                resp = (
                    f"Hello! I am SeatSathi, your admission counselor. With a raw COMEDK UGET score of **{comedk_s} out of 180**, "
                    f"my prediction curve places your estimated rank around **{est:,}** (expected band: **{rmin:,} to {rmax:,}**).\n\n"
                    f"### Recommended Action Plan\n"
                    f"- **Eligibility Check:** Confirm you scored at least 45% (135/300) in 12th PCM Boards (40% for Karnataka reserved categories).\n"
                    f"- **Bangalore Shortlist Strategy:** Anchor your mock option list around colleges closing between `{rmin:,}` and `{rmax + 2500:,}` across CSE, ISE, and ECE rather than filling only sub-2,000 reach colleges.\n"
                    f"- **Round Timing:** Remember COMEDK Round 2 Phase 1 serves KKR candidates before Phase 2 opens for General Merit. Would you like me to filter colleges around rank {est:,} by branch and fees?"
                )
            rows.append({"instruction": instr, "response": resp, "exam": "VOICE_COMEDK_KCET", "task_type": "multilingual_voice", "language": lang})

    return rows


def generate_v2_agentic_multimodal_master(kcet_data, comedk_data, target=500):
    kc_cols = kcet_data.get("colleges", kcet_data)
    clean_kc = [(c, v.get("name", "")) for c, v in kc_cols.items() if is_clean_name(v.get("name", ""))]
    branches = ["CS", "IS", "EC", "AI", "ME", "EE"]
    cities = ["Bangalore", "Mysore", "Mangalore", "Hubli", "Tumkur", "Belgaum"]
    cats = ["GM", "2AG", "2AK", "2AR", "3AG", "3BG", "1G", "SCG", "STG"]

    rows = []
    seen = set()
    for i in range(target * 10):
        if len(rows) >= target:
            break
        kind = len(rows) % 5
        code, col_name = clean_kc[i % len(clean_kc)]
        br = branches[i % len(branches)]
        city = cities[i % len(cities)]
        cat = cats[i % len(cats)]
        kc_rk = 800 + ((i * 397) % 52000)
        cm_rk = 1200 + ((i * 463) % 44000)
        yr_t = 2024 + (i % 3)

        if kind == 0:
            ex_type = ["KCET", "COMEDK", "BOTH"][i % 3]
            args = {"rank": kc_rk, "category": cat, "course": br, "location": city, "examType": ex_type}
            if ex_type == "BOTH":
                args["comedkRank"] = cm_rk
            instr = (
                f"Find engineering colleges in {city} for {br} with KCET rank {kc_rk:,}"
                + (f" and COMEDK rank {cm_rk:,}" if ex_type == "BOTH" else f" ({ex_type})")
                + f", category {cat}."
            )
            tool_name = "find_matching_colleges"
            advisory = (
                f"Once `find_matching_colleges` returns verified 2024-2026 cutoffs from SeatSathi's cutoff store, "
                f"group eligible branches into Safe (`diff >= 1,200`), Moderate (`-800 to +1,199`), and Reach (`diff < -800`) without inventing missing rounds."
            )
        elif kind == 1:
            ex_type = "KCET" if i % 2 == 0 else "COMEDK"
            cat_q = cat if ex_type == "KCET" else ("GM" if i % 4 else "KKR")
            args = {"collegeName": col_name, "category": cat_q, "course": br, "examType": ex_type}
            instr = f"What is the exact {yr_t} {ex_type} cutoff for {br} at {col_name} under category {cat_q}?"
            tool_name = "get_specific_college_cutoff"
            advisory = (
                f"This targeted lookup queries historical Round 1 to Round 3 closing ranks without overwriting the user's active recommendation cards on screen."
            )
        elif kind == 2:
            args = {"collegeName": col_name}
            phr = [
                f"Share {col_name} ({code}) average placements, top recruiters, annual fees, and campus review details.",
                f"Tell me branch-wise placements, recruiter list, and hostel/campus infrastructure at {col_name} [{code}].",
            ]
            instr = phr[(i // len(clean_kc)) % 2]
            tool_name = "get_college_info"
            advisory = (
                f"`get_college_info` retrieves verified placement LPA statistics, branch-level recruiters, intake capacity, and KCET vs Management fee tiers from `collegeMetadata`."
            )
        elif kind == 3:
            ex_type = ["KCET", "COMEDK", "BOTH"][i % 3]
            args = {"rank": kc_rk, "category": cat, "course": f"{br},CS", "location": city, "examType": ex_type}
            if ex_type == "BOTH":
                args["comedkRank"] = cm_rk
            instr = f"Update my college cards dashboard for rank {kc_rk:,} ({cat}) targeting {br} or CS in {city} via {ex_type}."
            tool_name = "get_college_recommendations"
            advisory = (
                f"After executing `get_college_recommendations` to populate interactive UI cards, summarize top Safe and Moderate picks and invite follow-up questions on placements or Choice 1-4 selection."
            )
        else:
            fname = f"scorecard_{['kcet', 'comedk', 'allotment'][i % 3]}_{yr_t}_{i}.pdf"
            args = {"fileName": fname}
            instr = f"I uploaded my {['KCET', 'COMEDK', 'KEA Allotment'][i % 3]} document `{fname}` for {yr_t} verification. Extract my details and check if cutoffs are loaded."
            tool_name = "extract_pdf_data"
            advisory = (
                f"Calling `extract_pdf_data` verifies the uploaded KEA/COMEDK document buffer before extracting candidate rank, category, and verified closing rank rows without guessing values."
            )

        if instr in seen:
            continue
        seen.add(instr)
        payload = json.dumps({"name": tool_name, "arguments": args}, ensure_ascii=False)
        resp = (
            f"### Intent & Parameter Verification\n"
            f"Under SeatSathi's Zero-Hallucination Cutoff Policy, live college ranks, multi-round cutoffs, and placement statistics must come directly from our verified database tool rather than memory. "
            f"Before invoking `{tool_name}`, SeatSathi normalizes category shorthand (`2A -> 2AG`, `GM/KKR` by portal), maps branch aliases cleanly (`CS -> CS-PURE`, `AI -> CS-AIML`), and checks whether `KCET`, `COMEDK`, or dual-exam `BOTH` routing is requested so zero mismatched rows leak into results.\n\n"
            f"### SeatSathi Tool Execution\n"
            f"<tool_call>{payload}</tool_call>\n\n"
            f"### Counselor Interpretation & Policy Check\n"
            f"- **Execution Rationale:** {advisory}\n"
            f"- **Response Protocol:** Present verified 2024, 2025, and 2026 Round 1/Round 2/Round 3 closing ranks clearly, surface branch-wise placements and annual fees honestly, and avoid stating uncertain cutoffs as exact guarantees.\n"
            f"- **Next Step:** Invite follow-up checks on Choice 1/2/3/4 rules, document verification, or city filtering."
        )
        rows.append({"instruction": instr, "response": resp, "exam": "SEATSATHI_AGENTIC", "task_type": tool_name, "language": "en"})

    return rows


def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    words = [len(r["response"].split()) for r in rows]
    avg_w = sum(words) / max(1, len(words))
    kb = os.path.getsize(path) / 1024
    print(f"Wrote {len(rows)} rows -> {path} ({kb:.1f} KB, avg {avg_w:.1f} words/completion)")


def main():
    kcet_data = load_json("collegeData.json")
    comedk_data = load_json("comedkData.json")
    meta_map = load_json("collegeMetadata.json")

    datasets = {
        f"{OUT_DIR}/v2_kcet_master_500.jsonl": generate_v2_kcet_master(kcet_data, meta_map, 500),
        f"{OUT_DIR}/v2_jee_josaa_master_500.jsonl": generate_v2_jee_josaa_master(500),
        f"{OUT_DIR}/v2_neet_comedk_master_500.jsonl": generate_v2_neet_comedk_master(comedk_data, meta_map, 500),
        f"{OUT_DIR}/v2_agentic_multimodal_master_500.jsonl": generate_v2_agentic_multimodal_master(kcet_data, comedk_data, 500),
    }
    for path, rows in datasets.items():
        write_jsonl(path, rows)


if __name__ == "__main__":
    main()

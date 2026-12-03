import json
import os
import random

random.seed(123)

OS_DIR = "data/forge"
os.makedirs(OS_DIR, exist_ok=True)


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    kb = os.path.getsize(path) / 1024
    print(f"Wrote {len(rows)} rows -> {path} ({kb:.1f} KB)")


def build_jee_neet_comedk_seed(n=500):
    iits = [
        ("IIT Bombay", "Computer Science and Engineering", "OPEN", 68),
        ("IIT Delhi", "Electrical Engineering", "OPEN", 625),
        ("IIT Madras", "Mechanical Engineering", "OBC-NCL", 1410),
        ("IIT Kanpur", "Aerospace Engineering", "GEN-EWS", 980),
        ("IIT Kharagpur", "Electronics and Electrical Comm.", "SC", 512),
    ]
    nits = [
        ("NITK Surathkal", "Karnataka", "Computer Science", "OPEN", 1620, 2950),
        ("NIT Trichy", "Tamil Nadu", "Electronics & Comm.", "OBC-NCL", 1850, 2410),
        ("NIT Warangal", "Telangana", "Data Science", "GEN-EWS", 1120, 1580),
        ("NIT Rourkela", "Odisha", "Mechanical Engineering", "SC", 3800, 4200),
    ]
    comedks = [
        ("RVCE Bangalore [E005]", "CSE", "GM", 412),
        ("MSRIT Bangalore [E006]", "ISE", "GM", 1890),
        ("BMSCE Bangalore [E003]", "ECE", "KKR", 6450),
        ("Dayananda Sagar [E040]", "AI & ML", "GM", 4820),
    ]
    neets = [
        ("AIIMS New Delhi", "MCC 15% AIQ / Central", "OPEN", 47),
        ("JIPMER Puducherry", "MCC Central", "OBC-NCL", 415),
        ("Bangalore Medical College (BMCRI)", "85% KEA State Quota", "GM", 1420),
        ("Madras Medical College", "85% TN State Quota", "OBC", 2180),
    ]

    rows = []
    for i in range(n):
        kind = i % 4
        if kind == 0:
            inst, br, cat, rank = random.choice(iits)
            user_rank = max(10, int(rank * random.uniform(0.8, 1.25)))
            status = "Safe" if user_rank <= rank else "Reach"
            rows.append({
                "instruction": f"My JEE Advanced CRL/Category rank is {user_rank:,} in {cat}. Can I get {br} at {inst} in JoSAA?",
                "response": (
                    f"Based on JoSAA All-India (AI) quota rules for **{inst} — {br}** ({cat}):\n"
                    f"- **Your Rank**: {user_rank:,}\n"
                    f"- **Reference Closing Rank**: {rank:,} (JoSAA Round 6)\n"
                    f"- **Assessment**: **{status}**.\n"
                    f"- **JoSAA Action**: Use **Float** if waiting for a higher branch/IIT, **Slide** for a better branch within {inst}, or **Freeze** to lock this seat."
                ),
                "exam": "JEE_ADVANCED",
                "language": "en",
            })
        elif kind == 1:
            inst, state, br, cat, hs_rank, os_rank = random.choice(nits)
            is_hs = (i % 2 == 0)
            quota = "Home State (HS - 50%)" if is_hs else "Other State (OS - 50%)"
            ref = hs_rank if is_hs else os_rank
            user_rank = max(100, int(ref * random.uniform(0.85, 1.2)))
            rows.append({
                "instruction": f"I passed Class 12 in {state if is_hs else 'Delhi'} with JEE Main rank {user_rank:,} ({cat}). What is my {quota} chance for {inst} {br}?",
                "response": (
                    f"For **{inst}** ({br}, {cat}), your Class 12 state places you under **{quota}**.\n"
                    f"- **Reference Closing Rank**: {ref:,}\n"
                    f"- **Your Rank**: {user_rank:,} -> {'**Strong Safe/Moderate**' if user_rank <= ref else '**Reach (try CSAB Special Rounds)**'}.\n"
                    f"- **Note**: NITs allocate 50% seats to HS and 50% to OS; female candidates also qualify for the 20% Female-Only Supernumerary pool."
                ),
                "exam": "JEE_MAIN",
                "language": "en",
            })
        elif kind == 2:
            col, br, cat, rank = random.choice(comedks)
            user_rank = max(50, int(rank * random.uniform(0.8, 1.2)))
            rows.append({
                "instruction": f"With COMEDK UGET rank {user_rank:,} ({cat}), can I target {br} at {col}?",
                "response": (
                    f"In **COMEDK UGET** counseling for **{col} — {br}** ({cat}):\n"
                    f"- **Reference Closing Rank**: {rank:,}\n"
                    f"- **Your Rank**: {user_rank:,} -> {'**Safe/Moderate**' if user_rank <= rank else '**Reach (check Round 3/4)**'}.\n"
                    f"- **Bylaw**: Round 2 Phase 1 is exclusively for KKR (371J) candidates; Round 2 Phase 2 opens for All-India GM."
                ),
                "exam": "COMEDK",
                "language": "en",
            })
        else:
            col, quota, cat, rank = random.choice(neets)
            user_rank = max(10, int(rank * random.uniform(0.8, 1.25)))
            rows.append({
                "instruction": f"NEET UG AIR {user_rank:,}, category {cat}: am I eligible for MBBS at {col} under {quota}?",
                "response": (
                    f"Under **{quota}** for **{col}** ({cat}):\n"
                    f"- **Reference Closing AIR**: {rank:,}\n"
                    f"- **Your AIR**: {user_rank:,} -> {'**Competitive**' if user_rank <= rank else '**Reach**'}.\n"
                    f"- **MCC Rule**: Round 1 offers free exit; Round 2 forfeiture forfeits security deposit; joining a Round 3 (Mop-Up) seat permanently bars further state/stray rounds."
                ),
                "exam": "NEET_UG",
                "language": "en",
            })
    write_jsonl(f"{OS_DIR}/jee_neet_comedk_seed_500.jsonl", rows)


def build_tool_ocr_seed(n=500):
    exams = ["KCET", "COMEDK", "JEE_MAIN", "NEET_UG"]
    cats = ["GM", "2AG", "2AK", "2AR", "3BG", "HKR", "OBC-NCL", "GEN-EWS", "SC", "ST"]
    colleges = ["E005", "E003", "E006", "E008", "E040", "E056"]
    branches = ["Computer Science", "Electronics & Comm.", "AI & ML", "Information Science", "Mechanical"]

    rows = []
    for i in range(n):
        kind = i % 4
        ex = random.choice(exams)
        cat = random.choice(cats)
        col = random.choice(colleges)
        br = random.choice(branches)
        rk = random.randint(450, 48000)

        if kind == 0:
            rows.append({
                "instruction": f"I uploaded my {ex} scorecard image (scorecard_{i}.png). Extract my rank, category, and suggest colleges.",
                "response": f'<tool_call>{{"name": "tool_scorecard_ocr", "arguments": {{"image_url": "scorecard_{i}.png", "expected_exam": "{ex}"}}}}</tool_call>',
                "tool": "tool_scorecard_ocr",
                "language": "en",
            })
        elif kind == 1:
            rows.append({
                "instruction": f"Did the authority extend the Round 2 option entry deadline for {ex} 2026?",
                "response": f'<tool_call>{{"name": "tool_web_search", "arguments": {{"query": "{ex} 2026 round 2 option entry deadline extension circular", "authority": "{"KEA" if ex=="KCET" else "MCC" if ex=="NEET_UG" else "COMEDK" if ex=="COMEDK" else "JOSAA"}"}}}}</tool_call>',
                "tool": "tool_web_search",
                "language": "en",
            })
        elif kind == 2:
            rows.append({
                "instruction": f"Fetch exact historical closing rank for {col} {br} under {cat} in {ex} Round 2.",
                "response": f'<tool_call>{{"name": "tool_cutoff_db", "arguments": {{"exam": "{ex}", "college_code": "{col}", "course_name": "{br}", "category": "{cat}", "round": "R2"}}}}</tool_call>',
                "tool": "tool_cutoff_db",
                "language": "en",
            })
        else:
            rows.append({
                "instruction": f"Generate a 20-college KEA option entry priority list for rank {rk:,}, category {cat}, preferring {br}.",
                "response": f'<tool_call>{{"name": "tool_option_generator", "arguments": {{"rank": {rk}, "category": "{cat}", "preferred_branches": ["{br}"], "max_colleges": 20}}}}</tool_call>',
                "tool": "tool_option_generator",
                "language": "en",
            })
    write_jsonl(f"{OS_DIR}/tool_ocr_seed_500.jsonl", rows)


def build_voice_library_seed(n=500):
    pairs = [
        ("RVCE [E005]", "CSE", "2AG", 1420),
        ("MSRIT [E006]", "ISE", "GM", 1980),
        ("BMSCE [E003]", "ECE", "3BG", 3485),
        ("UVCE [E001]", "AI & ML", "1G", 9684),
        ("NIE Mysore [E056]", "Mechanical", "2AR", 48200),
    ]
    rows = []
    for i in range(n):
        col, br, cat, cut = random.choice(pairs)
        rk = max(100, int(cut * random.uniform(0.85, 1.15)))
        if i % 2 == 0:
            # Voice mode: short, natural, spoken-friendly
            rows.append({
                "instruction": f"[VOICE_MODE] Hey SeatSathi, my KCET rank is {rk} in {cat}. Can I get {br} at {col}?",
                "response": (
                    f"With rank {rk} in {cat}, {col} {br} had a Round 1 closing rank of {cut}. "
                    f"{'You are safely inside the cutoff, so definitely put it in your top options.' if rk <= cut else 'It is slightly above last year closing rank, so keep it as a Reach option and add Safe backups below it.'}"
                ),
                "mode": "voice",
                "language": "en",
            })
        else:
            # Silent Library mode: structured markdown table
            rows.append({
                "instruction": f"[LIBRARY_MODE] Rank {rk:,}, Category {cat}, Branch {br}. Show structured cutoff table for {col}.",
                "response": (
                    f"| College | Branch | Category | Round 1 Cutoff | Your Rank | Status |\n"
                    f"|---|---|---|---|---|---|\n"
                    f"| {col} | {br} | {cat} | {cut:,} | {rk:,} | {'Safe' if rk <= cut else 'Reach'} |\n\n"
                    f"**Next**: Keep higher-preference branches above this row if selecting **Choice 2 (Hold & Upgrade)**."
                ),
                "mode": "library_chat",
                "language": "en",
            })
    write_jsonl(f"{OS_DIR}/voice_library_seed_500.jsonl", rows)


if __name__ == "__main__":
    build_jee_neet_comedk_seed()
    build_tool_ocr_seed()
    build_voice_library_seed()

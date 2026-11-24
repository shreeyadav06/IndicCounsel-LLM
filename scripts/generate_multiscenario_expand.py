import json
import random
import os
import re

random.seed(42)

LANGUAGES = {
    "en": "English",
    "kn": "Kannada",
    "hi": "Hindi",
    "ta": "Tamil",
    "te": "Telugu"
}

def load_canonical_data(path="data/forge/canonical_cutoffs.json"):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

# Archetype 1: Profile Counseling (40%)
def generate_profile_counseling(records):
    rec = random.choice(records)
    cat = rec["category"]
    rank = rec["cutoff_rank"]
    target_rank = max(100, int(rank * random.uniform(0.85, 1.15)))
    c_name = rec["college_name"]
    b_name = rec["branch_name"]
    c_code = rec["college_code"]

    # Pick 2 comparison colleges
    pool = [r for r in records if r["category"] == cat and r["round"] == rec["round"]]
    reach = [r for r in pool if r["cutoff_rank"] < target_rank * 0.90]
    safe = [r for r in pool if r["cutoff_rank"] > target_rank * 1.10]

    reach_rec = random.choice(reach) if reach else rec
    safe_rec = random.choice(safe) if safe else rec

    instruction = (
        f"I scored a KCET rank of {target_rank:,} in category {cat}. "
        f"Can I get admission for {b_name} in {c_name}? "
        f"What are my Safe, Moderate, and Reach options?"
    )

    response = (
        f"Based on official KEA Round {rec['round']} seat allotment cutoff data for category **{cat}**:\n\n"
        f"### 🎯 Evaluation for {c_name} ([{c_code}]) — {b_name}\n"
        f"- **Your Rank**: {target_rank:,}\n"
        f"- **Official Closing Rank**: {rank:,} ({rec['round']})\n"
        f"- **Probability**: {'**Safe** (high chance)' if target_rank <= rank else '**Reach** (moderate to low chance)'}\n\n"
        f"### 📊 College Recommendation Bands for Category {cat}:\n"
        f"1. **Reach**: {reach_rec['college_name']} ([{reach_rec['college_code']}]) - {reach_rec['branch_name']} (Cutoff: {reach_rec['cutoff_rank']:,})\n"
        f"2. **Moderate**: {c_name} ([{c_code}]) - {b_name} (Cutoff: {rank:,})\n"
        f"3. **Safe**: {safe_rec['college_name']} ([{safe_rec['college_code']}]) - {safe_rec['branch_name']} (Cutoff: {safe_rec['cutoff_rank']:,})\n\n"
        f"*Note: All cutoffs cite official KEA {rec['year']} {rec['round']} data. Cutoffs fluctuate based on candidate pool dynamics.*"
    )

    return {
        "archetype": "profile_counseling",
        "instruction": instruction,
        "response": response,
        "metadata": {
            "exam": "KCET",
            "category": cat,
            "rank": target_rank,
            "language": "en"
        }
    }

# Archetype 2: Tactical Bylaw & KEA Choice Advisory (25%)
def generate_bylaw_advisory(records):
    rec = random.choice(records)
    c_name = rec["college_name"]
    b_name = rec["branch_name"]
    c_code = rec["college_code"]

    scenarios = [
        {
            "q": f"I was allotted {b_name} at {c_name} ([{c_code}]) in KCET Round 1. However, I want to try for higher options in Round 2 while keeping this seat. Which choice should I select?",
            "a": (
                f"You must select **Choice 2** in the KEA portal.\n\n"
                f"### 📜 KEA Choice Rules Breakdown:\n"
                f"- **Choice 2 (Accept & Hold for Upgrade)**: You hold your allotted seat at **{c_name} ({b_name})** as a guaranteed fallback. You pay the prescribed fee and participate in Round 2 to compete only for options positioned *higher* than this in your option list.\n"
                f"- If a higher option is allotted in Round 2, your Round 1 seat is automatically cancelled and reallocated.\n"
                f"- If no higher option is allotted, your seat at {c_name} remains securely yours.\n\n"
                f"⚠️ **Caution**: Do NOT choose Choice 3 if you wish to retain this seat. Choice 3 completely forfeits your Round 1 allotment."
            )
        },
        {
            "q": "What happens if I select Choice 3 in KCET seat allotment?",
            "a": (
                "Selecting **Choice 3** means:\n\n"
                "1. **Seat Forfeiture**: You reject and surrender your currently allotted seat back to the general pool.\n"
                "2. **Round 2 Participation**: You proceed to Round 2 to compete for higher options.\n"
                "3. **Risk**: If no higher seat is allotted in Round 2, you have **no fallback**, as your previous seat has already been given to another candidate."
            )
        },
        {
            "q": "What is the Supernumerary Quota (SNQ) in KCET, and who is eligible?",
            "a": (
                "### 🎓 Supernumerary Quota (SNQ) in Karnataka:\n"
                "- **Extra Seats**: 5% additional seats over and above the sanctioned intake in each engineering branch.\n"
                "- **Tuition Fee Concession**: Eligible students do NOT pay regular tuition fees (standard: ₹1,00,000+). Instead, they only pay nominal university fees of ₹4,000–₹8,000 per year.\n"
                "- **Eligibility**: Family annual income must be under **₹8,00,000** with valid income certificate submitted during KEA document verification.\n"
                "- **Allotment**: Allotted strictly on KCET rank merit among eligible applicants."
            )
        }
    ]

    sc = random.choice(scenarios)
    return {
        "archetype": "tactical_bylaws",
        "instruction": sc["q"],
        "response": sc["a"],
        "metadata": {
            "exam": "KCET",
            "category": rec["category"],
            "language": "en"
        }
    }

# Archetype 3: Agentic Tool Invocation (20%)
def generate_tool_calling(records):
    tools = [
        {
            "q": "Has KEA extended the deadline for KCET Round 2 option entry?",
            "thought": "User is asking about live schedule updates and announcements. I must trigger tool_web_search.",
            "tool_call": {
                "name": "tool_web_search",
                "arguments": {"query": "KEA KCET round 2 option entry deadline extension notification", "authority": "KEA"}
            },
            "resp": "<tool_call>{\"name\": \"tool_web_search\", \"arguments\": {\"query\": \"KEA KCET round 2 option entry deadline extension notification\", \"authority\": \"KEA\"}}</tool_call>"
        },
        {
            "q": "Can you check the official 2024 cutoff for BMS College of Engineering ECE in 2AG category?",
            "thought": "User wants exact cutoff numbers. I will invoke tool_cutoff_db for deterministic database retrieval.",
            "tool_call": {
                "name": "tool_cutoff_db",
                "arguments": {"exam": "KCET", "college_code": "E003", "course_name": "Electronics & Communication", "category": "2AG", "round": "R1"}
            },
            "resp": "<tool_call>{\"name\": \"tool_cutoff_db\", \"arguments\": {\"exam\": \"KCET\", \"college_code\": \"E003\", \"course_name\": \"Electronics & Communication\", \"category\": \"2AG\", \"round\": \"R1\"}}</tool_call>"
        },
        {
            "q": "Here is my rank card image. Can you read my KCET rank and category?",
            "thought": "User provided an image. Trigger tool_scorecard_ocr.",
            "tool_call": {
                "name": "tool_scorecard_ocr",
                "arguments": {"expected_exam": "KCET", "image_url": "user_uploaded_scorecard.png"}
            },
            "resp": "<tool_call>{\"name\": \"tool_scorecard_ocr\", \"arguments\": {\"expected_exam\": \"KCET\", \"image_url\": \"user_uploaded_scorecard.png\"}}</tool_call>"
        }
    ]

    t = random.choice(tools)
    return {
        "archetype": "agentic_tool_calling",
        "instruction": t["q"],
        "response": t["resp"],
        "metadata": {
            "tool": t["tool_call"]["name"],
            "language": "en"
        }
    }

# Archetype 4: Direct Cutoff Precision (15%)
def generate_direct_cutoff(rec):
    c_name = rec["college_name"]
    b_name = rec["branch_name"]
    c_code = rec["college_code"]
    cat = rec["category"]
    rank = rec["cutoff_rank"]
    yr = rec["year"]
    rnd = rec["round"]

    instruction = f"What is the official KCET {yr} {rnd} closing cutoff rank for {b_name} at {c_name} for category {cat}?"
    response = (
        f"According to the official KEA {yr} {rnd} seat allotment cutoff notification, the closing rank for "
        f"**{b_name}** at **{c_name}** (Code: `[{c_code}]`) under category **{cat}** was **{rank:,}**."
    )

    return {
        "archetype": "direct_precision",
        "instruction": instruction,
        "response": response,
        "metadata": {
            "exam": "KCET",
            "year": yr,
            "round": rnd,
            "college_code": c_code,
            "category": cat,
            "cutoff_rank": rank,
            "language": "en"
        }
    }

# Multilingual Kannada Translator for Key Archetype Samples
def to_kannada_counseling(dialogue):
    meta = dialogue["metadata"]
    cat = meta.get("category", "GM")
    rank = meta.get("cutoff_rank", 10000)
    code = meta.get("college_code", "E005")

    kn_instruction = f"ನನ್ನ KCET ಶ್ರೇಣಿ (Rank) {rank:,}, ವರ್ಗ (Category) {cat}. ನನಗೆ [{code}] ಕಾಲೇಜಿನಲ್ಲಿ ಸೀಟು ಸಿಗಬಹುದೇ?"
    kn_response = (
        f"KEA ಅಧಿಕೃತ ಕಟ್‌ಆಫ್ ಮಾಹಿತಿಯ ಪ್ರಕಾರ, ವರ್ಗ **{cat}** ಅಡಿಯಲ್ಲಿ [{code}] ಕಾಲೇಜಿನ ಕಟ್‌ಆಫ್ ಶ್ರೇಣಿ **{rank:,}** ಆಗಿತ್ತು.\n\n"
        f"- **ಪರೀಕ್ಷೆ**: KCET\n"
        f"- **ವರ್ಗ (Category)**: {cat}\n"
        f"- **ಅಂತಿಮ ಶ್ರೇಣಿ (Cutoff Rank)**: {rank:,}\n\n"
        f"ನಿಮ್ಮ ಶ್ರೇಣಿಯು ಈ ಕಟ್‌ಆಫ್ ವ್ಯಾಪ್ತಿಯಲ್ಲಿದ್ದರೆ, ನಿಮಗೆ ಸೀಟು ಸಿಗುವ ಉತ್ತಮ ಅವಕಾಶವಿದೆ (Safe Option)."
    )

    return {
        "archetype": "multilingual_kannada",
        "instruction": kn_instruction,
        "response": kn_response,
        "metadata": {
            "exam": "KCET",
            "college_code": code,
            "category": cat,
            "cutoff_rank": rank,
            "language": "kn"
        }
    }

def main():
    records = load_canonical_data()
    print(f"Loaded {len(records)} canonical records.")

    output_path = "data/forge/multiscenario_expand_dataset.jsonl"
    total_target = 10000

    count_profile = int(total_target * 0.40)  # 4000
    count_bylaw = int(total_target * 0.25)    # 2500
    count_tool = int(total_target * 0.20)     # 2000
    count_direct = int(total_target * 0.15)   # 1500

    print(f"Generating Approach 2 multi-scenario dataset ({total_target} samples):")
    print(f" - Profile Counseling (40%): {count_profile}")
    print(f" - Tactical Bylaws (25%): {count_bylaw}")
    print(f" - Agentic Tool Triggers (20%): {count_tool}")
    print(f" - Direct Cutoff Precision (15%): {count_direct}")

    all_samples = []

    # 1. Profile Counseling
    for _ in range(count_profile):
        all_samples.append(generate_profile_counseling(records))

    # 2. Tactical Bylaws
    for _ in range(count_bylaw):
        all_samples.append(generate_bylaw_advisory(records))

    # 3. Agentic Tools
    for _ in range(count_tool):
        all_samples.append(generate_tool_calling(records))

    # 4. Direct Precision
    for _ in range(count_direct):
        rec = random.choice(records)
        all_samples.append(generate_direct_cutoff(rec))

    # Add 1,000 Kannada Multilingual translations for state language grounding
    print("Synthesizing Kannada regional grounding samples...")
    for _ in range(1000):
        rec = random.choice(records)
        sample = generate_direct_cutoff(rec)
        all_samples.append(to_kannada_counseling(sample))

    random.shuffle(all_samples)

    with open(output_path, "w", encoding="utf-8") as f:
        for s in all_samples:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")

    print(f"\nGenerated {len(all_samples)} total training samples -> {output_path}")

if __name__ == "__main__":
    main()

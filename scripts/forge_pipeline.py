import os
import re
import json
import glob

CATEGORIES = [
    '1G', '1K', '1R', 
    '2AG', '2AK', '2AR', 
    '2BG', '2BK', '2BR', 
    '3AG', '3AK', '3AR', 
    '3BG', '3BK', '3BR', 
    'GM', 'GMK', 'GMR', 
    'SCG', 'SCK', 'SCR', 
    'STG', 'STK', 'STR'
]

def parse_raw_cutoff_file(filepath, year=2024, round_name="R1"):
    records = []
    current_college_code = None
    current_college_name = None

    print(f"Processing raw text: {filepath} ({year} {round_name})...")
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line:
            continue

        # College line detection: e.g. "1 E001 University of Visvesvaraya College of Engineering Bangalore"
        col_match = re.search(r'^\d*\s*(E\d{3})\s+(.*)', line)
        if col_match:
            current_college_code = col_match.group(1).upper()
            current_college_name = col_match.group(2).strip()
            continue

        # Branch cutoff line detection:
        # e.g. "CS Computers 7386 -- 8647 6525 7849 7538 8757 -- 11860 3932 -- 5378 4259 7460"
        branch_match = re.match(r'^([A-Z]{2,4})\s+([A-Za-z\.\s]+?)\s+(\d{1,7}|--)(.*)', line)
        if branch_match and current_college_code:
            branch_code = branch_match.group(1).strip()
            branch_name = branch_match.group(2).strip()
            
            # Extract numbers/tokens from remaining line
            tokens_line = line[len(branch_code) + len(branch_name) + 1:].strip()
            # If branch name wrapped to next line, peek next line
            if i < len(lines) and not re.search(r'\d', tokens_line) and not re.search(r'^\d*\s*E\d{3}', lines[i]):
                extra = lines[i].strip()
                i += 1
                branch_name += " " + extra

            tokens = re.findall(r'\b\d{1,7}\b|--', tokens_line)
            for cat_idx, val in enumerate(tokens):
                if cat_idx >= len(CATEGORIES):
                    break
                cat = CATEGORIES[cat_idx]
                if val != '--' and val.isdigit():
                    rank = int(val)
                    records.append({
                        "exam": "KCET",
                        "year": year,
                        "round": round_name,
                        "college_code": current_college_code,
                        "college_name": current_college_name,
                        "branch_code": branch_code,
                        "branch_name": branch_name,
                        "category": cat,
                        "cutoff_rank": rank
                    })

    return records

def create_sft_dialogue(record):
    """Creates a high-fidelity instruction-response pair for SFT."""
    c_name = record["college_name"]
    b_name = record["branch_name"]
    cat = record["category"]
    rank = record["cutoff_rank"]
    yr = record["year"]
    rnd = record["round"]
    code = record["college_code"]

    instruction = f"What was the KCET {yr} {rnd} cutoff rank for {b_name} at {c_name} ([{code}]) for category {cat}?"
    response = (
        f"According to the official KEA {yr} {rnd} seat allotment data, the closing cutoff rank for "
        f"{b_name} at {c_name} (College Code: [{code}]) for category **{cat}** was **{rank:,}**.\n\n"
        f"- **Exam**: KCET\n"
        f"- **Allotment Round**: {rnd}\n"
        f"- **Category**: {cat}\n"
        f"- **Closing Rank**: {rank:,}"
    )

    return {
        "instruction": instruction,
        "response": response,
        "metadata": {
            "exam": "KCET",
            "year": yr,
            "round": rnd,
            "college_code": code,
            "category": cat,
            "cutoff_rank": rank
        }
    }

def main():
    os.makedirs("data/forge", exist_ok=True)
    all_cutoffs = []

    # Ingest KCET raw coordinate text files
    raw_files = glob.glob("data/extracted/*_raw.txt")
    for rf in raw_files:
        base = os.path.basename(rf)
        match = re.search(r'(\d{4})_(R\d)', base)
        if match:
            y = int(match.group(1))
            r = match.group(2)
            cutoffs = parse_raw_cutoff_file(rf, year=y, round_name=r)
            print(f"Extracted {len(cutoffs)} cutoff records from {base}")
            all_cutoffs.extend(cutoffs)

    # Ingest extracted_cutoffs.json
    json_path = "data/extracted/extracted_cutoffs.json"
    if os.path.exists(json_path):
        with open(json_path, 'r', encoding='utf-8') as f:
            jdata = json.load(f)
        for item in jdata:
            if "cutoffRank" in item and item["cutoffRank"]:
                all_cutoffs.append({
                    "exam": "KCET",
                    "year": item.get("year", 2026),
                    "round": item.get("round", "R1"),
                    "college_code": item.get("code", "UNKNOWN"),
                    "college_name": item.get("name", "Unknown College"),
                    "branch_code": item.get("branch", "ENGG"),
                    "branch_name": item.get("branch", "Engineering"),
                    "category": item.get("category", "GM"),
                    "cutoff_rank": int(item["cutoffRank"])
                })

    print(f"\nTotal canonical cutoff records aggregated: {len(all_cutoffs)}")

    # Save canonical dataset
    canonical_path = "data/forge/canonical_cutoffs.json"
    with open(canonical_path, "w", encoding="utf-8") as f:
        json.dump(all_cutoffs, f, indent=2)
    print(f"Saved canonical records to {canonical_path}")

    # Generate SFT instruction-response training pairs
    sft_path = "data/forge/sft_training_pairs.jsonl"
    with open(sft_path, "w", encoding="utf-8") as f:
        for rec in all_cutoffs:
            dialogue = create_sft_dialogue(rec)
            f.write(json.dumps(dialogue, ensure_ascii=False) + "\n")

    print(f"Generated {len(all_cutoffs)} SFT training pairs in {sft_path}")

if __name__ == "__main__":
    main()


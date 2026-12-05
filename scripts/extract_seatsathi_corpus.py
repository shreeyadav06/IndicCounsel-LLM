"""Extract pure Indian admissions & Indic-localized rows from Adaption augmented exports."""

import argparse
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.abspath("."))
from blueprint.policy_linter import BlueprintPolicyLinter

DEFAULT_INPUT = "v2_kcet_master_500.jsonl (augmented).jsonl"
DEFAULT_OUTPUT = "data/release/seatsathi_kcet_clean_multilingual.jsonl"

COUNSELING_RE = re.compile(
    r"kcet|comedk|kea\b|josaa|csab|neet|seatsathi|puc\s*pcm|allotment|50:50|option\s*entry|"
    r"choice\s*[1-4]|supernumerary|snq|article\s*371|\(E\d{3}\)|\[E\d{3}\]|"
    r"ಕೌನ್ಸೆಲಿಂಗ್|ರ್ಯಾಂಕ್|ಕಟ್[‌\u200c]?ಆಫ್|ಸೀಟ್|"
    r"कौंसलिंग|काउंसलिंग|रैंक|कटऑफ|सीट|"
    r"கல்லூரி|கட்ஆஃப்|கவுன்சிலিং|மதிப்பெண்|"
    r"కౌన్సెలింగ్|ర్యాంక్|కటాఫ్|సీట్|"
    r"കൗൺസിലിംഗ്|റാങ്ക്|കട്ട്ഓഫ്|സീറ്റ്|"
    r"কাউন্সেলিং|র‍্যাঙ্ক|কাটঅফ|সিট",
    re.I,
)

OFF_TOPIC_RE = re.compile(
    r"\bLSAT\b|\bBenzyl\b|Definite Integrals|Penal Code|6th graders|Data Structures and Algorithms",
    re.I,
)

SCRIPT_PATTERNS = [
    ("kn", re.compile(r"[\u0C80-\u0CFF]")),
    ("bn", re.compile(r"[\u0980-\u09FF]")),
    ("ta", re.compile(r"[\u0B80-\u0BFF]")),
    ("te", re.compile(r"[\u0C00-\u0C7F]")),
    ("ml", re.compile(r"[\u0D00-\u0D7F]")),
    ("gu", re.compile(r"[\u0A80-\u0AFF]")),
    ("deva_hi_mr", re.compile(r"[\u0900-\u0963\u0966-\u097F]")),
]


def detect_script(text: str) -> str:
    best_code = "en"
    best_hits = 0
    for code, pat in SCRIPT_PATTERNS:
        hits = len(pat.findall(text))
        if hits > best_hits:
            best_hits = hits
            best_code = code
    return best_code


def extract_clean_corpus(input_path: str, output_path: str) -> dict:
    linter = BlueprintPolicyLinter()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    seen_prompts = set()
    lang_counts = collections.Counter()
    stats = collections.Counter()
    total_words = 0

    with open(input_path, "r", encoding="utf-8") as fin, open(output_path, "w", encoding="utf-8") as fout:
        for line in fin:
            if not line.strip():
                continue
            stats["total_scanned"] += 1
            row = json.loads(line)
            if row.get("expand_row_source") is not None:
                stats["skipped_expand_other"] += 1
                continue

            instr = (row.get("enhanced_prompt") or row.get("original_prompt") or "").strip()
            resp = (row.get("enhanced_completion") or row.get("original_completion") or "").strip()
            if not instr or not resp:
                stats["skipped_empty"] += 1
                continue

            combined = f"{instr} {resp}"
            if OFF_TOPIC_RE.search(combined):
                stats["skipped_off_topic"] += 1
                continue

            is_academic = row.get("domain") == "academic-education"
            if not is_academic and not COUNSELING_RE.search(combined):
                stats["skipped_non_counseling"] += 1
                continue

            norm_key = " ".join(instr.lower().split())
            if norm_key in seen_prompts:
                stats["skipped_duplicate"] += 1
                continue
            seen_prompts.add(norm_key)

            audit = linter.audit_record({"instruction": instr, "response": resp, "metadata": {}})
            if not audit["passed"]:
                stats["skipped_blueprint_violation"] += 1
                continue

            lang = detect_script(combined)
            lang_counts[lang] += 1
            total_words += len(resp.split())
            stats["kept_clean"] += 1

            record = {
                "instruction": instr,
                "response": resp,
                "language": lang,
                "source": "adaption_v2_kcet_clean",
            }
            fout.write(json.dumps(record, ensure_ascii=False) + "\n")

    stats["avg_response_words"] = round(total_words / max(1, stats["kept_clean"]), 1)
    stats["languages"] = dict(lang_counts)
    return dict(stats)


def main():
    parser = argparse.ArgumentParser(description="Extract clean SeatSathi corpus from Adaption augmented export.")
    parser.add_argument("--input", default=DEFAULT_INPUT)
    parser.add_argument("--output", default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    summary = extract_clean_corpus(args.input, args.output)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

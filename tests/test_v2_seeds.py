"""Quality, uniqueness, length, and Blueprint compliance checks for v2 seeds."""

import json
import os
import sys

sys.path.insert(0, os.path.abspath("."))
from blueprint.policy_linter import BlueprintPolicyLinter

V2_FILES = [
    "data/forge/v2_kcet_master_500.jsonl",
    "data/forge/v2_jee_josaa_master_500.jsonl",
    "data/forge/v2_neet_comedk_master_500.jsonl",
    "data/forge/v2_agentic_multimodal_master_500.jsonl",
]


def verify_all_v2_seeds():
    linter = BlueprintPolicyLinter()
    for path in V2_FILES:
        assert os.path.exists(path), f"Missing v2 dataset: {path}"
        with open(path, "r", encoding="utf-8") as f:
            rows = [json.loads(line) for line in f if line.strip()]

        assert len(rows) == 500, f"{path}: expected 500 rows, got {len(rows)}"
        unique_prompts = {r["instruction"] for r in rows}
        assert len(unique_prompts) == 500, f"{path}: duplicate prompts found ({len(unique_prompts)}/500)"

        bad_headers = [r for r in rows if "course name" in r["instruction"].lower() or "course name" in r["response"].lower()]
        assert not bad_headers, f"{path}: PDF header artifact found in {len(bad_headers)} rows"

        word_counts = [len(r["response"].split()) for r in rows]
        avg_words = sum(word_counts) / len(word_counts)
        min_words = min(word_counts)
        assert avg_words >= 130.0, f"{path}: avg words {avg_words:.1f} below 130 threshold"
        assert min_words >= 85, f"{path}: min words {min_words} below 85 floor"

        audit = linter.audit_batch(path)
        assert audit["compliance_percentage"] == 100.0, f"{path}: violations {audit['sample_violations']}"
        print(f"PASS {path}: 500 unique rows | avg {avg_words:.1f}w (min {min_words}w) | 100.0% Blueprint")


if __name__ == "__main__":
    verify_all_v2_seeds()
    print("ALL 4 V2 MASTER DATASETS VERIFIED (2000/2000 PASS).")

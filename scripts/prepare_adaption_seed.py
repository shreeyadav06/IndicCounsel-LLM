import json
import os

def create_clean_seed(input_path="data/forge/multiscenario_expand_dataset.jsonl", output_path="data/forge/adaption_seed_500.jsonl", target_per_bucket=None):
    if target_per_bucket is None:
        target_per_bucket = {
            "profile_counseling": 180,
            "tactical_bylaws": 110,
            "agentic_tool_calling": 90,
            "direct_precision": 70,
            "multilingual_kannada": 50
        }

    buckets = {k: [] for k in target_per_bucket}

    with open(input_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            arch = rec.get("archetype", "direct_precision")
            if arch in buckets and len(buckets[arch]) < target_per_bucket[arch]:
                # Keep flat string fields only to prevent nested Arrow/Parquet schema errors on Adaption
                clean_rec = {
                    "instruction": str(rec["instruction"]),
                    "response": str(rec["response"]),
                    "archetype": str(arch),
                    "language": str(rec.get("metadata", {}).get("language", "en"))
                }
                buckets[arch].append(clean_rec)

            if all(len(buckets[k]) >= target_per_bucket[k] for k in target_per_bucket):
                break

    all_seed = []
    for k, items in buckets.items():
        all_seed.extend(items)

    with open(output_path, "w", encoding="utf-8") as f:
        for item in all_seed:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    size_kb = os.path.getsize(output_path) / 1024
    print(f"Created {len(all_seed)} clean flat-schema seed records -> {output_path} ({size_kb:.1f} KB)")
    for k, items in buckets.items():
        print(f" - {k}: {len(items)}")

if __name__ == "__main__":
    create_clean_seed()


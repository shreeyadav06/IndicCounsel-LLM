import json
import re
import os
import sys

class BlueprintPolicyLinter:
    def __init__(self, policy_path="blueprint/counseling_policies.json"):
        with open(policy_path, "r", encoding="utf-8") as f:
            self.policy_spec = json.load(f)
        self.policies = {p["id"]: p for p in self.policy_spec["policies"]}

    def audit_record(self, record):
        """
        Audits a single conversation/SFT record against Blueprint policies.
        record schema: {"instruction": str, "response": str, "metadata": dict}
        """
        violations = []
        penalty_score = 0.0

        resp = record.get("response", "")
        meta = record.get("metadata", {})

        # 1. Zero-hallucination cutoff check:
        # Detect ungrounded cutoff/rank approximations like "approx cutoff 4500" or "around rank 8000"
        cutoff_approx = (
            re.search(r'(?:cutoff|closing)[^.\n]{0,25}(?:around|approx|estimated|roughly)[^.\n]{0,15}\b\d{3,6}\b', resp, re.I) or
            re.search(r'(?:around|approx|roughly)[^.\n]{0,15}(?:cutoff|closing|rank)[^.\n]{0,15}\b\d{3,6}\b', resp, re.I)
        )
        if cutoff_approx and "official" not in resp.lower() and "round" not in resp.lower():
            p = self.policies["BP_ZERO_HALLUCINATION_CUTOFF"]
            violations.append({
                "policy": p["id"],
                "penalty": p["penalty_weight"],
                "reason": "Vague or ungrounded cutoff approximation detected without official round citation."
            })
            penalty_score += p["penalty_weight"]

        # 2. Category check: Ensure recognized category code
        cat = meta.get("category")
        if cat and cat not in self.policies["BP_CATEGORY_PRECISION"]["valid_categories"]:
            p = self.policies["BP_CATEGORY_PRECISION"]
            violations.append({
                "policy": p["id"],
                "penalty": p["penalty_weight"],
                "reason": f"Invalid reservation category code: '{cat}'."
            })
            penalty_score += p["penalty_weight"]

        # 3. KEA Choice logic check: Choice 3 must never be advised to retain a seat
        if "choice 3" in resp.lower() and "keep" in resp.lower() and "seat" in resp.lower():
            p = self.policies["BP_KEA_CHOICE_EXPLANATION"]
            violations.append({
                "policy": p["id"],
                "penalty": p["penalty_weight"],
                "reason": "Critical error: Claiming Choice 3 allows candidate to keep their allotted seat."
            })
            penalty_score += p["penalty_weight"]

        compliance_rate = max(0.0, 100.0 - (penalty_score * 25.0))
        return {
            "passed": len(violations) == 0,
            "violations": violations,
            "penalty_score": penalty_score,
            "compliance_rate": compliance_rate
        }

    def audit_batch(self, jsonl_path):
        total = 0
        passed = 0
        all_violations = []

        with open(jsonl_path, "r", encoding="utf-8") as f:
            for idx, line in enumerate(f):
                line = line.strip()
                if not line:
                    continue
                total += 1
                rec = json.loads(line)
                res = self.audit_record(rec)
                if res["passed"]:
                    passed += 1
                else:
                    all_violations.append((idx, res["violations"]))

        compliance_pct = (passed / total * 100) if total > 0 else 0
        return {
            "total_records": total,
            "passed_records": passed,
            "compliance_percentage": compliance_pct,
            "violations_count": len(all_violations),
            "sample_violations": all_violations[:5]
        }

if __name__ == "__main__":
    linter = BlueprintPolicyLinter()
    print("Blueprint Policy Linter initialized successfully.")
    for pid, p in linter.policies.items():
        print(f" - [{p['severity']}] {pid} (Penalty: {p['penalty_weight']}): {p['name']}")

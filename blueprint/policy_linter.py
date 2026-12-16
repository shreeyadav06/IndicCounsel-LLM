import json
import re
import os
import sys

_CLAUSE_SPLIT_RE = re.compile(
    r"(?<=[.!?;:\n])\s+|[\r\n]+|(?:^|\n)\s*[\*\-•]\s+|\b(?:whereas|unlike|however|while|but)\b|\bor\b(?=\s+[\"']?choice\s*[1-4])"
)
_RETAIN_VERBS = (
    r"(?:keep|keeps|keeping|retain|retains|retaining|hold|holds|holding|"
    r"preserve|preserves|preserving)"
)
_FORWARD_CHOICE3_RE = re.compile(rf"\bchoice\s*3\b([^.!?\n]{{0,80}}?)\b{_RETAIN_VERBS}\b[^.!?\n]{{0,40}}\bseat\b")
_REVERSE_CHOICE3_RE = re.compile(rf"([^.!?\n]{{0,25}})\b{_RETAIN_VERBS}\b[^.!?\n]{{0,45}}\bseat\b([^.!?\n]{{0,60}}?)\bchoice\s*3\b")
_REVERSE_SELECT_RE = re.compile(r"\b(?:use|used|using|select|selecting|choose|choosing|pick|picking|opt\s+for|opting\s+for|via|by|with)\b")
_NEGATION_RE = re.compile(
    r"\b(?:not|never|no|doesn't|don't|cannot|can't|won't|lose|loses|losing|"
    r"forfeit|forfeits|forfeiting|surrender|surrenders|surrendering|reject|rejects|rejecting|"
    r"give up|gives up|giving up|relinquish|relinquishes|relinquishing|without|instead of|drop|drops)\b"
)


_DIRECT_ANTI_CHOICE3_RE = re.compile(
    r"\b(?:not|never|don't|do not|cannot|can't|avoid|skip|instead of)\s+(?:(?:use|using|select|selecting|choose|choosing|pick|picking|opt\s+for|take|taking)\s+)?choice\s*3\b"
)


def _violates_choice3_retain(resp: str) -> bool:
    """Flag clauses asserting Choice 3 keeps/retains a seat without negation."""
    cleaned = re.sub(r"[*_`]+", "", resp.lower())
    for clause in _CLAUSE_SPLIT_RE.split(cleaned):
        if "choice 3" not in clause or _DIRECT_ANTI_CHOICE3_RE.search(clause):
            continue
        fwd = _FORWARD_CHOICE3_RE.search(clause)
        if fwd and not _NEGATION_RE.search(fwd.group(1)):
            return True
        rev = _REVERSE_CHOICE3_RE.search(clause)
        if rev and not _NEGATION_RE.search(rev.group(1)) and not _NEGATION_RE.search(rev.group(2)) and not re.search(r"\bchoice\s*[124]\b", rev.group(2)) and _REVERSE_SELECT_RE.search(rev.group(2)):
            return True
    return False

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
        if _violates_choice3_retain(resp):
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

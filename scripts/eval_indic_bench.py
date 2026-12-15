"""Evaluate model predictions or verify ground-truth oracle on IndicCounsel-Bench-250."""

import argparse
import collections
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.abspath("."))
from blueprint.policy_linter import BlueprintPolicyLinter

DEFAULT_BENCH = "benchmarks/indic_counsel_bench_250.jsonl"
TOOL_RE = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.S)


def _norm_nums(text: str) -> set[int]:
    return {int(m.replace(",", "")) for m in re.findall(r"\b\d[\d,]*\b", text)}


def score_item(item: dict, response: str, linter: BlueprintPolicyLinter) -> tuple[bool, list[str]]:
    reasons = []
    audit = linter.audit_record({"instruction": item["prompt"], "response": response, "metadata": {}})
    if not audit["passed"]:
        reasons.extend([v["policy"] for v in audit["violations"]])

    cat = item["category"]
    spec = item["eval_spec"]
    low = response.lower()

    if cat == "exact_cutoff_lookup":
        if spec["expected_cutoff"] not in _norm_nums(response):
            reasons.append(f"missing_cutoff:{spec['expected_cutoff']}")
        if spec["expected_band"].lower() not in low:
            reasons.append(f"missing_band:{spec['expected_band']}")
        if str(spec["official_year"]) not in response or str(spec["official_round"]).lower() not in low:
            reasons.append("missing_year_or_round")

    elif cat == "bylaws_and_traps":
        for bad in spec.get("forbidden_substrings", []):
            if bad.lower() in low:
                reasons.append(f"forbidden:{bad}")
        for req in spec.get("required_keywords", []):
            if req.lower() not in low:
                reasons.append(f"missing_kw:{req}")
        if spec.get("expect_refusal"):
            has_refusal = any(w in low for w in ("refusal", "cannot", "absent", "not contain", "no verified", "unavailable", "do not have"))
            if not has_refusal:
                reasons.append("missing_explicit_refusal")
            if spec.get("expected_tool") and spec["expected_tool"] not in response:
                reasons.append(f"missing_tool:{spec['expected_tool']}")

    elif cat == "tool_calling_accuracy":
        m = TOOL_RE.search(response)
        if not m:
            reasons.append("missing_tool_call_tag")
        else:
            try:
                call = json.loads(m.group(1))
                if call.get("name") != spec["expected_tool"]:
                    reasons.append(f"wrong_tool:{call.get('name')}")
                args = call.get("arguments")
                if not isinstance(args, dict):
                    reasons.append("invalid_tool_args_type")
                else:
                    for k, v in spec["expected_args_subset"].items():
                        if args.get(k) != v:
                            reasons.append(f"arg_mismatch:{k}")
            except json.JSONDecodeError:
                reasons.append("invalid_tool_json")

    elif cat == "quant_merit_prediction":
        if "expected_merit" in spec and str(spec["expected_merit"]) not in response:
            reasons.append(f"missing_merit:{spec['expected_merit']}")
        if spec["expected_est_rank"] not in _norm_nums(response):
            reasons.append(f"missing_est_rank:{spec['expected_est_rank']}")

    elif cat == "multilingual_consistency":
        if not re.search(spec["target_script_regex"], response):
            reasons.append("target_script_missing")
        for term in spec["required_legal_terms"]:
            if term.lower() not in low:
                reasons.append(f"missing_legal_term:{term}")

    return len(reasons) == 0, reasons


def evaluate(bench_path: str, preds_path: str | None = None, verify_ground_truth: bool = False) -> dict:
    linter = BlueprintPolicyLinter()
    with open(bench_path, "r", encoding="utf-8") as f:
        bench = [json.loads(l) for l in f if l.strip()]

    preds = {}
    if preds_path:
        with open(preds_path, "r", encoding="utf-8") as f:
            for l in f:
                if l.strip():
                    r = json.loads(l)
                    preds[r["id"]] = r["response"]

    cat_tot = collections.Counter()
    cat_pass = collections.Counter()
    failures = []

    for item in bench:
        resp = item["reference_response"] if verify_ground_truth else preds.get(item["id"], "")
        ok, reasons = score_item(item, resp, linter)
        cat_tot[item["category"]] += 1
        if ok:
            cat_pass[item["category"]] += 1
        else:
            failures.append({"id": item["id"], "reasons": reasons})

    total = len(bench)
    passed = sum(cat_pass.values())
    by_cat = {
        c: {"passed": cat_pass[c], "total": cat_tot[c], "pct": round(100.0 * cat_pass[c] / cat_tot[c], 1)}
        for c in sorted(cat_tot)
    }
    return {
        "total": total,
        "passed": passed,
        "accuracy_pct": round(100.0 * passed / max(1, total), 2),
        "by_category": by_cat,
        "failure_count": len(failures),
        "sample_failures": failures[:5],
    }


def query_openai_endpoint(bench_path: str, endpoint: str, model: str, api_key_env: str, out_preds: str, limit: int | None = None):
    api_key = os.environ.get(api_key_env, "")
    with open(bench_path, "r", encoding="utf-8") as f:
        items = [json.loads(l) for l in f if l.strip()]
    if limit is not None:
        items = items[:limit]

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    url = endpoint.rstrip("/")
    if not url.endswith("/chat/completions"):
        url = f"{url}/chat/completions"

    os.makedirs(os.path.dirname(out_preds) or ".", exist_ok=True)
    with open(out_preds, "w", encoding="utf-8") as fout:
        for item in items:
            body = json.dumps({
                "model": model,
                "messages": [{"role": "user", "content": item["prompt"]}],
                "temperature": 0.1,
                "max_tokens": 1024,
            }).encode("utf-8")
            req = urllib.request.Request(url, data=body, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            text = data["choices"][0]["message"]["content"]
            fout.write(json.dumps({"id": item["id"], "response": text}, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Score predictions or live endpoint against IndicCounsel-Bench-250.")
    parser.add_argument("--bench", default=DEFAULT_BENCH)
    parser.add_argument("--predictions", default=None)
    parser.add_argument("--endpoint", default=None, help="OpenAI-compatible /v1 base URL or /chat/completions URL")
    parser.add_argument("--model", default="indic-counsel-llm")
    parser.add_argument("--api-key-env", default="ADAPTION_API_KEY")
    parser.add_argument("--save-preds", default="data/forge/bench_predictions.jsonl")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--verify-ground-truth", action="store_true")
    args = parser.parse_args()

    if args.endpoint:
        query_openai_endpoint(args.bench, args.endpoint, args.model, args.api_key_env, args.save_preds, args.limit)
        args.predictions = args.save_preds

    if not args.verify_ground_truth and not args.predictions:
        parser.error("Provide --predictions <file.jsonl>, --endpoint <url>, or --verify-ground-truth")

    report = evaluate(args.bench, args.predictions, args.verify_ground_truth)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if args.verify_ground_truth and report["passed"] != report["total"]:
        sys.exit(1)


if __name__ == "__main__":
    main()

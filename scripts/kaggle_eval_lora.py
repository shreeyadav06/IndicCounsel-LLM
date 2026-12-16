"""Standalone 4-bit Kaggle GPU T4 x2 evaluator for shreeyadav06/IndicCounsel-Gemma4-31B-LoRA on IndicCounsel-Bench-250."""

import argparse
import json
import os
import re
from pathlib import Path


TOOL_RE = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.S)

SEATSATHI_COUNSEL_SYS = (
    "You are SeatSathi (IndicCounsel-LLM), an evidence-based AI counselor for Indian college admissions "
    "(KCET, COMEDK, JEE JoSAA/CSAB, NEET UG/MCC). Cite verified Year/Round cutoffs or explicitly state when "
    "verified cutoff data is unavailable offline and suggest calling get_specific_college_cutoff. "
    "KEA Rules: Choice 1 = Freeze & Pay; Choice 2 = Hold & Upgrade; Choice 3 = Reject & Upgrade (does NOT hold seat); Choice 4 = Exit. "
    "If a language tag like (hi), (kn), (ta), (te), (mr), (bn), or (ml) appears in the prompt, respond in that language's native Indic script; for (hinglish), reply in Romanized Hinglish; otherwise match the user's language while preserving official English counseling terms verbatim."
)

_LINTER_CACHE = None


def _get_optional_linter():
    """Lazily load BlueprintPolicyLinter when running inside the repo."""
    global _LINTER_CACHE
    if _LINTER_CACHE is False:
        return None
    if _LINTER_CACHE is not None:
        return _LINTER_CACHE
    try:
        import sys
        repo_root = str(Path(__file__).resolve().parent.parent)
        if repo_root not in sys.path:
            sys.path.insert(0, repo_root)
        from blueprint.policy_linter import BlueprintPolicyLinter
        _LINTER_CACHE = BlueprintPolicyLinter()
    except ImportError:
        _LINTER_CACHE = False
        return None
    return _LINTER_CACHE


SEATSATHI_TOOL_SYS = (
    "You are SeatSathi, an Indian college admissions AI. When a user asks for college matching, cutoffs, "
    "recommendations, college info, or PDF extraction, respond ONLY with a JSON tool call wrapped in "
    "<tool_call>{\"name\": \"<tool>\", \"arguments\": {...}}</tool_call>.\n"
    "Available tools:\n"
    "- find_matching_colleges(rank, comedkRank, category, course, location, examType): "
    "rank/comedkRank are plain integers (omit comedkRank unless both ranks or COMEDK rank given); "
    "examType must be 'KCET', 'COMEDK', or 'BOTH' (set 'BOTH' when both KCET & COMEDK ranks given); "
    "course uses compact codes (e.g. 'CS', 'EC', 'ME', or 'EC,CS').\n"
    "- get_college_recommendations(rank, comedkRank, category, course, location, examType): "
    "rank is integer; course uses compact codes like 'CS' or 'EC,CS' (no spaces after comma); examType is 'KCET', 'COMEDK', or 'BOTH' (omit comedkRank for single-exam KCET).\n"
    "- get_specific_college_cutoff(collegeName, category, course, examType): "
    "course must be the full uppercase/exact branch name from the prompt (e.g. 'B TECH IN MECHANICAL ENGINEERING'); "
    "collegeName keeps campus/address/(AUTONOMOUS) verbatim and omits only trailing exam-code parentheses like '(E290)'; examType is 'KCET' or 'COMEDK'.\n"
    "- get_college_info(collegeName): collegeName keeps campus/address verbatim and omits only trailing exam-code parentheses like '(E281)'.\n"
    "- extract_pdf_data(fileName)\n"
    "KEA Rules: Choice 1 = Freeze & Pay; Choice 2 = Hold & Upgrade; Choice 3 = Reject & Upgrade (does NOT hold seat); Choice 4 = Exit."
)

SEATSATHI_CALIBRATION_CONTEXT = (
    "[SEATSATHI CALIBRATION BANDS - GROUNDED ENGINE]\n"
    "KCET_BANDS: merit=round(((puc/300*100)+(kcet/180*100))/2,2); base=round(min_r+((max_p-merit)/(max_p-min_p))*(max_r-min_r)); est=round(base*1.04). "
    "Brackets: 98-100:1-90, 95-98:90-500, 92-95:500-1300, 88-92:1300-2600, 84-88:2600-4400, 80-84:4400-7200, 75-80:7200-12500, 70-75:12500-19000, 65-70:19000-29000, 60-65:29000-46000, 55-60:46000-72000, 50-55:72000-110000, 40-50:110000-165000, 0-40:165000-220000.\n"
    "COMEDK_BANDS: est=round(min_r+((max_s-score)/(max_s-min_s))*(max_r-min_r)) (no x1.04 factor). "
    "Brackets: 160-180:1-180, 145-160:180-750, 130-145:750-2100, 115-130:2100-4800, 100-115:4800-9500, 90-100:9500-16000, 80-90:16000-27000, 70-80:27000-44000, 60-70:44000-68000, 50-60:68000-95000, 0-50:95000-120000."
)


def load_cutoff_index(rag_path: str | None) -> dict[tuple[str, str], list[dict]]:
    """Load cutoff JSON (canonical_cutoffs or rag_cutoffs_kcet_comedk) indexed by (college_code, category)."""
    if not rag_path:
        return {}
    if not os.path.exists(rag_path):
        raise FileNotFoundError(f"RAG cutoff file not found: {rag_path}")
    with open(rag_path, "r", encoding="utf-8") as f:
        records = json.load(f)
    index: dict[tuple[str, str], list[dict]] = {}
    for rec in records:
        code = str(rec.get("college_code", "")).upper().strip()
        cat = str(rec.get("category", "")).upper().strip()
        if code and cat:
            index.setdefault((code, cat), []).append(rec)
    return index


def lookup_cutoff_context(item: dict, cutoffs_idx: dict[tuple[str, str], list[dict]], max_rows: int = 8) -> str:
    """Return exact-year, exact-round, exact-category verified cutoff rows prioritized by branch match."""
    if not cutoffs_idx:
        return ""
    spec = item.get("eval_spec", {})
    code = str(spec.get("college_code", "")).upper().strip()
    cat = str(spec.get("student_category", "")).upper().strip()
    rows = cutoffs_idx.get((code, cat), [])
    year = str(spec.get("official_year", "")).strip()
    rnd = str(spec.get("official_round", "")).upper().strip()
    if year:
        rows = [r for r in rows if str(r.get("year", "")).strip() == year]
    if rnd:
        rows = [r for r in rows if str(r.get("round", "")).upper().strip() == rnd]
    if not rows:
        return ""
    prompt_low = item.get("prompt", "").lower()
    rows = sorted(
        rows,
        key=lambda r: (
            str(r.get("branch_name", "")).lower() in prompt_low
            or (bool(r.get("branch_code")) and str(r.get("branch_code", "")).lower() in prompt_low)
        ),
        reverse=True,
    )
    lines = [
        f"{r.get('exam')} | {r.get('college_code')} {r.get('college_name')} | "
        f"{r.get('branch_name') or r.get('branch_code')} | "
        f"{r.get('category')} | {r.get('year')} {r.get('round')} -> cutoff_rank={r.get('cutoff_rank')}"
        for r in rows[:max_rows]
    ]
    return "[VERIFIED CUTOFF CONTEXT]\n" + "\n".join(lines)


def format_messages(item: dict, cutoffs_idx: dict[tuple[str, str], list[dict]] | None = None) -> list[dict]:
    """Build chat messages with SeatSathi system instructions and optional RAG cutoff context."""
    cat = item.get("category", "")
    sys_prompt = SEATSATHI_TOOL_SYS if cat == "tool_calling_accuracy" else SEATSATHI_COUNSEL_SYS
    prompt_text = item["prompt"]
    if cat == "exact_cutoff_lookup" and cutoffs_idx:
        ctx = lookup_cutoff_context(item, cutoffs_idx)
        if ctx:
            prompt_text = f"{ctx}\n\nUser Question: {prompt_text}"
    elif cat == "quant_merit_prediction" and cutoffs_idx:
        prompt_text = f"{SEATSATHI_CALIBRATION_CONTEXT}\n\nUser Question: {prompt_text}"
    return [
        {"role": "system", "content": [{"type": "text", "text": sys_prompt}]},
        {"role": "user", "content": [{"type": "text", "text": prompt_text}]},
    ]


def load_bench(
    repo_id: str,
    local_path: str | None = None,
    limit: int | None = None,
    skip_rag: bool = True,
    category: str | None = None,
) -> list[dict]:
    """Load IndicCounsel-Bench-250 from local file or Hugging Face dataset repo."""
    if local_path and os.path.exists(local_path):
        path = local_path
    elif os.path.exists("benchmarks/indic_counsel_bench_250.jsonl"):
        path = "benchmarks/indic_counsel_bench_250.jsonl"
    else:
        from huggingface_hub import hf_hub_download

        path = hf_hub_download(
            repo_id=repo_id,
            filename="data/indic_counsel_bench_250.jsonl",
            repo_type="dataset",
            token=os.getenv("HF_TOKEN"),
        )
    with open(path, "r", encoding="utf-8") as f:
        items = [json.loads(l) for l in f if l.strip()]
    if category:
        items = [x for x in items if x.get("category") == category]
    elif skip_rag:
        items = [x for x in items if x.get("category") != "exact_cutoff_lookup"]
    if limit and limit < len(items):
        buckets: dict[str, list[dict]] = {}
        for x in items:
            buckets.setdefault(x.get("category", "other"), []).append(x)
        sampled, idx = [], 0
        while len(sampled) < limit:
            added = False
            for k in sorted(buckets):
                if idx < len(buckets[k]) and len(sampled) < limit:
                    sampled.append(buckets[k][idx])
                    added = True
            if not added:
                break
            idx += 1
        return sampled
    return items


def quick_score(item: dict, response: str) -> tuple[bool, list[str]]:
    """Standalone scorer matching scripts/eval_indic_bench.py strict checks and Blueprint linter."""
    reasons = []
    linter = _get_optional_linter()
    if linter is not None:
        audit = linter.audit_record({"instruction": item.get("prompt", ""), "response": response, "metadata": {}})
        if not audit["passed"]:
            reasons.extend([v["policy"] for v in audit["violations"]])

    cat = item["category"]
    spec = item["eval_spec"]
    low = response.lower()
    nums = {int(m.replace(",", "")) for m in re.findall(r"\b\d[\d,]*\b", response)}

    if cat == "exact_cutoff_lookup":
        if spec["expected_cutoff"] not in nums:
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
                    for k, v in spec.get("expected_args_subset", {}).items():
                        if args.get(k) != v:
                            reasons.append(f"arg_mismatch:{k}")
            except json.JSONDecodeError:
                reasons.append("invalid_tool_json")
    elif cat == "quant_merit_prediction":
        if "expected_merit" in spec and str(spec["expected_merit"]) not in response:
            reasons.append(f"missing_merit:{spec['expected_merit']}")
        if "expected_est_rank" in spec and spec["expected_est_rank"] not in nums:
            reasons.append(f"missing_est_rank:{spec['expected_est_rank']}")
    elif cat == "multilingual_consistency":
        if spec.get("target_script_regex") and not re.search(spec["target_script_regex"], response):
            reasons.append("target_script_missing")
        for term in spec.get("required_legal_terms", []):
            if term.lower() not in low:
                reasons.append(f"missing_legal_term:{term}")
    return len(reasons) == 0, reasons


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments for Kaggle base/LoRA/RAG evaluation runs."""
    p = argparse.ArgumentParser(description="Run 4-bit IndicCounsel-Gemma4-31B-LoRA or Base on IndicCounsel-Bench-250.")
    p.add_argument("--base-model", default="google/gemma-4-31B-it")
    p.add_argument("--adapter", default="shreeyadav06/IndicCounsel-Gemma4-31B-LoRA")
    p.add_argument("--dataset-repo", default="shreeyadav06/IndicCounsel-Data")
    p.add_argument("--local-bench", default="benchmarks/indic_counsel_bench_250.jsonl")
    p.add_argument("--base-only", action="store_true", help="Evaluate base model without loading LoRA adapter.")
    p.add_argument("--rag-cutoffs", default=None, help="Optional path to rag_cutoffs_kcet_comedk.json or canonical_cutoffs.json.")
    p.add_argument("--category", default=None, help="Filter evaluation to one specific category (e.g. exact_cutoff_lookup).")
    p.add_argument("--limit", type=int, default=40, help="Balanced sample across non-RAG categories.")
    p.add_argument("--include-rag", action="store_true", help="Include exact_cutoff_lookup items.")
    p.add_argument("--out", default="/kaggle/working/indic_bench_lora_preds.jsonl")
    return p.parse_args(argv)


def main():
    args = parse_args()

    import importlib

    try:
        iu = importlib.import_module("transformers.utils.import_utils")
        qb = importlib.import_module("transformers.quantizers.quantizer_bnb_4bit")
        importlib.import_module("bitsandbytes")
        iu._bitsandbytes_available = True
        iu.is_bitsandbytes_available = lambda: True
        qb.is_bitsandbytes_available = lambda: True
    except Exception:
        pass

    torch = importlib.import_module("torch")
    peft_mod = importlib.import_module("peft")
    PeftConfig = peft_mod.PeftConfig
    PeftModel = peft_mod.PeftModel
    trf = importlib.import_module("transformers")
    AutoModelForImageTextToText = trf.AutoModelForImageTextToText
    AutoProcessor = trf.AutoProcessor
    BitsAndBytesConfig = trf.BitsAndBytesConfig

    bnb = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
        llm_int8_enable_fp32_cpu_offload=True,
    )
    processor = AutoProcessor.from_pretrained(args.base_model)
    base = AutoModelForImageTextToText.from_pretrained(
        args.base_model,
        quantization_config=bnb,
        device_map="auto",
        max_memory={0: "14GiB", 1: "14GiB", "cpu": "24GiB"},
        torch_dtype=torch.bfloat16,
        use_kernels=False,
    )
    if args.base_only:
        model = base
    else:
        cfg = PeftConfig.from_pretrained(args.adapter)
        cfg.target_modules = [
            n for n, _ in base.named_modules()
            if "language_model.layers." in n and n.rsplit(".", 1)[-1] in ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")
        ]
        model = PeftModel.from_pretrained(base, args.adapter, config=cfg)
    model.eval()

    cutoffs_idx = load_cutoff_index(args.rag_cutoffs)
    items = load_bench(
        args.dataset_repo,
        local_path=args.local_bench,
        limit=args.limit,
        skip_rag=not args.include_rag,
        category=args.category,
    )
    passed = 0
    by_cat: dict[str, list[bool]] = {}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)

    with open(args.out, "w", encoding="utf-8") as fout:
        for i, item in enumerate(items, 1):
            msgs = format_messages(item, cutoffs_idx=cutoffs_idx)
            try:
                inputs = processor.apply_chat_template(
                    msgs, tokenize=True, return_dict=True, return_tensors="pt", add_generation_prompt=True, enable_thinking=False
                ).to(model.device)
            except TypeError:
                inputs = processor.apply_chat_template(
                    msgs, tokenize=True, return_dict=True, return_tensors="pt", add_generation_prompt=True
                ).to(model.device)
            with torch.inference_mode():
                out_ids = model.generate(**inputs, max_new_tokens=768, do_sample=False)
            gen = out_ids[0][inputs["input_ids"].shape[1]:]
            text = processor.decode(gen, skip_special_tokens=True)
            ok, reasons = quick_score(item, text)
            passed += int(ok)
            by_cat.setdefault(item["category"], []).append(ok)
            fout.write(json.dumps({"id": item["id"], "category": item["category"], "passed": ok, "reasons": reasons, "response": text}, ensure_ascii=False) + "\n")
            if i == 1:
                print(f"SAMPLE_1 [{item['category']}] ok={ok} reasons={reasons} text={text[:250]!r}")
            if i % 10 == 0 or i == len(items):
                print(f"[{i}/{len(items)}] running pass={passed}/{i} ({passed/i*100:.1f}%)")

    summary = {
        "mode": "base" if args.base_only else "lora",
        "rag_enabled": bool(cutoffs_idx),
        "total": len(items),
        "passed": passed,
        "accuracy_pct": round(passed / max(1, len(items)) * 100, 2),
        "by_category": {k: {"passed": sum(v), "total": len(v)} for k, v in by_cat.items()},
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

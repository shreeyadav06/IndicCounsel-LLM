"""Standalone 4-bit Kaggle GPU T4 x2 evaluator for shreeyadav06/IndicCounsel-Gemma4-31B-LoRA on IndicCounsel-Bench-250."""

import argparse
import json
import os
import re
from pathlib import Path


SEATSATHI_TOOL_SYS = (
    "You are SeatSathi, an Indian college admissions AI. When a user asks for college matching, cutoffs, "
    "recommendations, college info, or PDF extraction, respond ONLY with a JSON tool call wrapped in "
    "<tool_call>{\"name\": \"<tool>\", \"arguments\": {...}}</tool_call>.\n"
    "Available tools: find_matching_colleges(rank, category, course, location, examType, comedkRank), "
    "get_specific_college_cutoff(collegeCode, branch, category, year, round), "
    "get_college_recommendations(rank, category, course, examType), "
    "get_college_info(collegeCode), extract_pdf_data(filePath).\n"
    "KEA Rules: Choice 1 = Freeze & Pay; Choice 2 = Hold & Upgrade; Choice 3 = Reject & Upgrade (does NOT hold seat); Choice 4 = Exit."
)


def load_bench(repo_id: str, local_path: str | None = None, limit: int | None = None, skip_rag: bool = True) -> list[dict]:
    """Load IndicCounsel-Bench-250 from local file or Hugging Face dataset repo."""
    if local_path and os.path.exists(local_path):
        path = local_path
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
    if skip_rag:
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
    """Standalone scorer matching scripts/eval_indic_bench.py core rules."""
    reasons = []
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
    elif cat == "tool_calling_accuracy":
        if "<tool_call>" not in response:
            reasons.append("missing_tool_call_tag")
    elif cat == "quant_merit_prediction":
        if not nums:
            reasons.append("missing_numeric_prediction")
    return len(reasons) == 0, reasons


def main():
    p = argparse.ArgumentParser(description="Run 4-bit IndicCounsel-Gemma4-31B-LoRA on IndicCounsel-Bench-250 (Kaggle 2x T4).")
    p.add_argument("--base-model", default="google/gemma-4-31B-it")
    p.add_argument("--adapter", default="shreeyadav06/IndicCounsel-Gemma4-31B-LoRA")
    p.add_argument("--dataset-repo", default="shreeyadav06/IndicCounsel-Data")
    p.add_argument("--limit", type=int, default=40, help="Balanced sample across non-RAG categories.")
    p.add_argument("--include-rag", action="store_true", help="Include exact_cutoff_lookup items.")
    p.add_argument("--out", default="/kaggle/working/indic_bench_lora_preds.jsonl")
    args = p.parse_args()

    import importlib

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
    cfg = PeftConfig.from_pretrained(args.adapter)
    cfg.target_modules = [
        n for n, _ in base.named_modules()
        if "language_model.layers." in n and n.rsplit(".", 1)[-1] in ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")
    ]
    model = PeftModel.from_pretrained(base, args.adapter, config=cfg)
    model.eval()

    items = load_bench(args.dataset_repo, limit=args.limit, skip_rag=not args.include_rag)
    passed = 0
    by_cat: dict[str, list[bool]] = {}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)

    with open(args.out, "w", encoding="utf-8") as fout:
        for i, item in enumerate(items, 1):
            msgs = [{"role": "user", "content": [{"type": "text", "text": item["prompt"]}]}]
            if item["category"] == "tool_calling_accuracy":
                msgs.insert(0, {"role": "system", "content": [{"type": "text", "text": SEATSATHI_TOOL_SYS}]})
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
        "total": len(items),
        "passed": passed,
        "accuracy_pct": round(passed / max(1, len(items)) * 100, 2),
        "by_category": {k: {"passed": sum(v), "total": len(v)} for k, v in by_cat.items()},
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

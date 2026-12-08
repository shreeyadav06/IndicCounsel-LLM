"""Official Adaption Python SDK orchestrator for Week 3 SFT, DPO Alignment, and Voice Localization.

Reads ADAPTION_API_KEY from environment variables only (never store keys in code).
Default mode validates parameters and prints API payload/credit estimate (--execute to submit).
"""

import argparse
import json
import os
import sys
import urllib.request

API_BASE = "https://api.prod.adaptionlabs.ai/api/v1"
TARGET_V3_SFT_ID = "42947cec-7e40-4b0d-bc2c-ff3a79bd9049"
TARGET_V3_DPO_ID = "d42c50d1-032f-44ec-aa99-412838dde77e"

SEATSATHI_BLUEPRINT = (
    "You are SeatSathi (IndicCounsel-LLM), an evidence-based AI counselor for Indian college admissions "
    "(KCET, COMEDK, JEE JoSAA/CSAB, NEET UG/MCC). Enforce these rules:\n"
    "1. Provide extensive, structured step-by-step analytical reasoning (200+ words).\n"
    "2. Zero-Hallucination Cutoff Policy: cite official Year/Round data or emit a <tool_call>.\n"
    "3. Segregate quotas strictly (GM, 2AG, 2AK, 2AR, 3BG, SCG, STG, SNQ, KKR/HKR Article 371J).\n"
    "4. Preserve KEA Choice 1-4 (Choice 2 holds & upgrades; Choice 3 surrenders seat), JoSAA Float/Slide/Freeze, and MCC Round 3 debarment.\n"
    "5. Match user language across 9 Indian languages while keeping official legal terms verbatim."
)

INDIA_LOCALE_PAIRS = [
    {"country": "IN", "language": code}
    for code in ("kn", "hi", "ta", "te", "mr", "bn", "ml", "gu")
]


def _resolve_api_key() -> str:
    key = os.environ.get("ADAPTION_API_KEY", "").strip()
    if not key and os.path.exists(".env"):
        with open(".env", "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("ADAPTION_API_KEY="):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
                    break
    if not key:
        raise RuntimeError("Missing ADAPTION_API_KEY in environment or gitignored .env.")
    return key


def _rest_json(path: str, method: str = "GET", payload: dict | None = None) -> dict:
    headers = {"Authorization": f"Bearer {_resolve_api_key()}"}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(f"{API_BASE}{path}", data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=45) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_adaption_client():
    """Lazily import official Adaption SDK and initialize from ADAPTION_API_KEY."""
    key = _resolve_api_key()
    try:
        from adaption import Adaption
    except ImportError as exc:
        raise RuntimeError("Install Adaption SDK first: pip install adaption") from exc
    return Adaption(api_key=key)


def build_action_plan(
    action: str,
    dataset_id: str | None,
    file_path: str | None,
    model_id: str | None = None,
    reasoning_col: str | None = None,
    hallucination_mitigation: bool = False,
    warm_start_hf: str | None = None,
    voucher: str | None = None,
    max_iterations: int = 5,
    invent_rows: int = 10000,
) -> dict:
    """Construct verified Adaption SDK payload for each Week 3 track."""
    if action == "adapt-sft":
        return {
            "sdk_call": "client.datasets.adapt",
            "file_path": file_path or "data/forge/v5_apex_1500_sft.jsonl",
            "dataset_id": dataset_id,
            "kwargs": {
                "column_mapping": {"prompt": "instruction", "completion": "response"},
                "training_type": "instruction_dataset",
                "recipe_specification": {
                    "recipes": {
                        "reasoning_traces": True,
                        "prompt_rephrase": True,
                        "deduplication": True,
                    }
                },
                "brand_controls": {
                    "length": "extensive",
                    "hallucination_mitigation": hallucination_mitigation,
                    "blueprint": SEATSATHI_BLUEPRINT,
                },
            },
        }
    if action == "invent-admissions":
        return {
            "sdk_call": "client.datasets.invent",
            "dataset_id": None,
            "kwargs": {
                "name": f"indic_counsel_invent_{invent_rows}",
                "training_type": "instruction_dataset",
                "domains": ["academic_education"],
                "subdomains": ["academic_education.college_admissions"],
                "rows": invent_rows,
                "dataset_prompt": (
                    "Indian engineering and medical college admissions counseling (KCET, COMEDK, JEE JoSAA/CSAB, NEET UG/MCC): "
                    "exact rank-to-cutoff analysis, category reservations (GM, 2AG, 2AK, 2AR, 3BG, SCG, STG, SNQ, Article 371J), "
                    "KEA Choice 1-4 rules, JoSAA Float/Slide/Freeze, and MCC Round 3 debarment."
                ),
            },
        }
    if action in ("list-models", "status"):
        return {"sdk_call": f"rest.{action}", "dataset_id": None, "kwargs": {}}
    if action == "autoscientist-sft":
        kw = {
            "dataset_id": dataset_id,
            "model": model_id or "google/gemma-4-31B-it",
            "training_method": "instruction",
            "hyperparams": {"training_type": "full"},
            "augmentation_domain_rows": 12000,
            "augmentation_general_rows": 10000,
            "max_iterations": max_iterations,
            "target_win_rate": 0.95,
        }
        if warm_start_hf:
            kw["warm_start"] = {"hf_repo": warm_start_hf}
        if voucher:
            kw["voucher"] = voucher
        if reasoning_col:
            kw["column_mapping"] = {
                "prompt": "enhanced_prompt",
                "completion": "enhanced_completion",
                "reasoning_trace": reasoning_col,
            }
        return {"sdk_call": "client.autoscientist.create", "dataset_id": dataset_id, "kwargs": kw}
    if action == "autoscientist-dpo":
        kw = {
            "dataset_id": dataset_id,
            "model": model_id or "google/gemma-4-31B-it",
            "training_method": "alignment",
            "hyperparams": {"training_type": "full"},
            "augmentation_domain_rows": 12000,
            "augmentation_general_rows": 10000,
            "max_iterations": max_iterations,
            "target_win_rate": 0.95,
        }
        if warm_start_hf:
            kw["warm_start"] = {"hf_repo": warm_start_hf}
        if voucher:
            kw["voucher"] = voucher
        return {"sdk_call": "client.autoscientist.create", "dataset_id": dataset_id, "kwargs": kw}
    if action == "localize-voice":
        return {
            "sdk_call": "client.datasets.adapt",
            "file_path": file_path or "data/forge/v3_voice_9lang_3000.jsonl",
            "dataset_id": dataset_id,
            "kwargs": {
                "column_mapping": {"prompt": "instruction", "completion": "response"},
                "training_type": "instruction_dataset",
                "localize": {"pairs": INDIA_LOCALE_PAIRS, "sample_rate": 1.0},
                "expand": {"similar_rows": 5000, "domain_rows": 5000, "general_rows": 0},
                "brand_controls": {
                    "length": "extensive",
                    "hallucination_mitigation": True,
                    "blueprint": SEATSATHI_BLUEPRINT,
                },
            },
        }
    raise ValueError(f"Unsupported action: {action}")


def run_action(
    action: str,
    dataset_id: str | None,
    file_path: str | None,
    execute: bool,
    estimate_only: bool,
    model_id: str | None = None,
    reasoning_col: str | None = None,
    hallucination_mitigation: bool = False,
    warm_start_hf: str | None = None,
    voucher: str | None = None,
    max_iterations: int = 5,
    invent_rows: int = 10000,
):
    plan = build_action_plan(
        action,
        dataset_id,
        file_path,
        model_id=model_id,
        reasoning_col=reasoning_col,
        hallucination_mitigation=hallucination_mitigation,
        warm_start_hf=warm_start_hf,
        voucher=voucher,
        max_iterations=max_iterations,
        invent_rows=invent_rows,
    )
    if action == "list-models":
        for m in _rest_json("/autoscientist/models")["models"]:
            print(f"{m['id']} | size={m.get('model_size')} | methods={m.get('methods')} | train_with_reasoning={m.get('train_with_reasoning')}")
        return
    if action == "status":
        for ds_id in (TARGET_V3_SFT_ID, TARGET_V3_DPO_ID):
            d = _rest_json(f"/datasets/{ds_id}")
            print(f"DATASET {ds_id[:8]} | {d.get('name')} | status={d.get('status')} | rows={d.get('row_count')} | eval={d.get('evaluation_summary')}")
        for r in _rest_json("/autoscientist")["runs"]:
            print(f"RUN {r['id'][:8]} | {r['status']:9s} | {r['model']:28s} | it={r['iterations_completed']}/{r['max_iterations']} | win={r['best_win_rate']}")
        return
    if not execute and not estimate_only:
        print(json.dumps({"mode": "dry-run", "plan": plan}, indent=2))
        return

    client = get_adaption_client()
    if plan["sdk_call"] == "client.datasets.invent":
        res = client.datasets.invent(estimate=estimate_only or not execute, **plan["kwargs"])
        print("datasets.invent result:", res)
        return

    ds_id = plan["dataset_id"]
    if not ds_id:
        up_file = plan.get("file_path")
        if not up_file or not os.path.exists(up_file):
            raise FileNotFoundError(f"Provide --dataset-id or existing --file (checked {up_file})")
        ds = client.datasets.upload_file(up_file)
        ds_id = ds.dataset_id
        print(f"Uploaded {up_file} -> dataset_id={ds_id}")

    if plan["sdk_call"] == "client.datasets.adapt":
        res = client.datasets.adapt(ds_id, estimate=estimate_only or not execute, **plan["kwargs"])
        print("datasets.adapt result:", res)
    else:
        kw = dict(plan["kwargs"])
        kw["dataset_id"] = ds_id
        res = client.autoscientist.create(**kw)
        print("autoscientist.create result:", res.id, getattr(res, "status", ""))


def main():
    parser = argparse.ArgumentParser(description="Safe Adaption Labs SDK runner (Week 3 SFT, DPO & Voice).")
    parser.add_argument(
        "--action",
        required=True,
        choices=(
            "status",
            "list-models",
            "adapt-sft",
            "autoscientist-sft",
            "autoscientist-dpo",
            "localize-voice",
            "invent-admissions",
        ),
    )
    parser.add_argument("--dataset-id", default=None)
    parser.add_argument("--file", default=None)
    parser.add_argument("--model", default=None, help="Optional model ID from list-models.")
    parser.add_argument("--reasoning-trace-col", default=None, help="Map reasoning_trace column when model supports train_with_reasoning.")
    parser.add_argument("--web-grounding", action="store_true", help="Enable hallucination_mitigation web search (off by default for offline cutoffs).")
    parser.add_argument("--warm-start-hf", default=None, help="Hugging Face repo (owner/repo) for WarmStart DPO/SFT.")
    parser.add_argument("--voucher", default=None, help="Optional organizer discount voucher code.")
    parser.add_argument("--max-iterations", type=int, default=5)
    parser.add_argument("--rows", type=int, default=10000, help="Row count for invent-admissions.")
    parser.add_argument("--estimate", action="store_true", help="Call API with estimate=True (no charge).")
    parser.add_argument("--execute", action="store_true", help="Actually submit billable run on Adaption.")
    args = parser.parse_args()
    run_action(
        args.action,
        args.dataset_id,
        args.file,
        args.execute,
        args.estimate,
        model_id=args.model,
        reasoning_col=args.reasoning_trace_col,
        hallucination_mitigation=args.web_grounding,
        warm_start_hf=args.warm_start_hf,
        voucher=args.voucher,
        max_iterations=args.max_iterations,
        invent_rows=args.rows,
    )


if __name__ == "__main__":
    main()

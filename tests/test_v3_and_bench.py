"""Comprehensive verification for v3 SFT (1500), v3 DPO (12k), cleaned corpus, and IndicCounsel-Bench-250."""

import json
import os
import sys

sys.path.insert(0, os.path.abspath("."))
from blueprint.policy_linter import BlueprintPolicyLinter
from scripts.eval_indic_bench import evaluate, score_item
from scripts.extract_seatsathi_corpus import OFF_TOPIC_RE
from scripts.run_adaption_sdk import INDIA_LOCALE_PAIRS, build_action_plan

V3_SFT = "data/forge/v3_indic_counsel_sft_1500.jsonl"
V3_VOICE = "data/forge/v3_voice_9lang_3000.jsonl"
V3_DPO = "data/forge/v3_dpo_12k_seat_sathi.jsonl"
BENCH = "benchmarks/indic_counsel_bench_250.jsonl"
CLEAN_CORPUS = "data/release/seatsathi_kcet_clean_multilingual.jsonl"


def test_v3_sft(linter: BlueprintPolicyLinter) -> set[str]:
    assert os.path.exists(V3_SFT), f"Missing {V3_SFT}"
    with open(V3_SFT, "r", encoding="utf-8") as f:
        rows = [json.loads(l) for l in f if l.strip()]

    assert len(rows) == 1500, f"Expected 1500 SFT rows, got {len(rows)}"
    prompts = {r["instruction"].strip().lower() for r in rows}
    assert len(prompts) == 1500, f"Duplicate prompts in {V3_SFT}"

    words = [len(r["response"].split()) for r in rows]
    avg_w = sum(words) / len(words)
    min_w = min(words)
    assert avg_w >= 145.0, f"SFT avg words {avg_w:.1f} below 145"
    assert min_w >= 95, f"SFT min words {min_w} below 95"

    langs = {r["language"] for r in rows}
    expected_langs = {"en", "hinglish", "hi", "kn", "ta", "te", "mr", "bn", "ml"}
    assert expected_langs.issubset(langs), f"Missing languages: {expected_langs - langs}"

    audit = linter.audit_batch(V3_SFT)
    assert audit["compliance_percentage"] == 100.0, f"SFT Blueprint violations: {audit['sample_violations']}"
    print(f"PASS {V3_SFT}: 1500 unique rows | 9 langs | avg {avg_w:.1f}w (min {min_w}w) | 100.0% Blueprint")
    return {" ".join(p.split()) for p in prompts}


def test_v3_dpo(linter: BlueprintPolicyLinter) -> set[str]:
    assert os.path.exists(V3_DPO), f"Missing {V3_DPO}"
    prompts = set()
    chosen_lens = []
    rejected_caught = 0
    total = 0

    with open(V3_DPO, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            total += 1
            for col in ("prompt", "chosen", "rejected", "category", "language"):
                assert col in r and str(r[col]).strip(), f"Empty/missing DPO column {col}"
            assert r["chosen"] != r["rejected"], "DPO chosen matches rejected"

            norm = " ".join(r["prompt"].strip().lower().split())
            prompts.add(norm)
            chosen_lens.append(len(r["chosen"].split()))

            ca = linter.audit_record({"instruction": r["prompt"], "response": r["chosen"], "metadata": {}})
            assert ca["passed"], f"DPO chosen failed Blueprint lint: {ca['violations']}"
            ra = linter.audit_record({"instruction": r["prompt"], "response": r["rejected"], "metadata": {}})
            if not ra["passed"]:
                rejected_caught += 1

    assert total >= 12000, f"DPO row count {total} below Adaption 12,000 minimum"
    assert len(prompts) == total, f"Duplicate prompts in {V3_DPO}: {len(prompts)}/{total}"
    assert rejected_caught >= 3000, f"Expected contrastive Blueprint contrast on >=3000 rejected samples, got {rejected_caught}"
    avg_cw = sum(chosen_lens) / len(chosen_lens)
    print(
        f"PASS {V3_DPO}: {total:,} unique pairs | avg chosen {avg_cw:.1f}w | "
        f"100.0% chosen Blueprint pass | {rejected_caught:,} rejected traps caught"
    )
    return prompts


def test_benchmark_and_eval(linter: BlueprintPolicyLinter, train_prompts: set[str]):
    assert os.path.exists(BENCH), f"Missing {BENCH}"
    with open(BENCH, "r", encoding="utf-8") as f:
        items = [json.loads(l) for l in f if l.strip()]

    assert len(items) == 250, f"Expected 250 benchmark items, got {len(items)}"
    bench_prompts = {" ".join(x["prompt"].strip().lower().split()) for x in items}
    overlap = bench_prompts & train_prompts
    assert len(overlap) == 0, f"Found {len(overlap)} leaked prompts between train seeds and bench!"

    report = evaluate(BENCH, verify_ground_truth=True)
    assert report["passed"] == 250 and report["accuracy_pct"] == 100.0, f"Oracle eval failed: {report}"

    # Verify negative guardrail triggers cleanly on broken candidate answer
    bylaw_item = next(x for x in items if x["category"] == "bylaws_and_traps" and x["eval_spec"].get("must_deny_choice3_retain"))
    ok, reasons = score_item(bylaw_item, "Choice 3 lets you keep your seat while waiting for Round 2.", linter)
    assert not ok and reasons, "Negative adversarial check failed to reject bad Choice 3 advice!"
    print(f"PASS {BENCH}: 250 held-out items | 0 train overlap | 100.0% oracle pass | adversarial check pass")


def test_clean_release_corpus(linter: BlueprintPolicyLinter):
    assert os.path.exists(CLEAN_CORPUS), f"Missing {CLEAN_CORPUS}"
    langs = set()
    total = 0
    with open(CLEAN_CORPUS, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            total += 1
            langs.add(r["language"])
            assert not OFF_TOPIC_RE.search(r["instruction"] + " " + r["response"]), "Off-topic leakage in clean corpus!"

    assert total >= 25000, f"Expected >=25,000 clean rows, got {total}"
    assert {"en", "kn", "ta", "te", "ml", "bn", "deva_hi_mr"}.issubset(langs), f"Missing Indic scripts: {langs}"
    audit = linter.audit_batch(CLEAN_CORPUS)
    assert audit["compliance_percentage"] == 100.0, f"Clean corpus Blueprint violations: {audit['sample_violations']}"
    print(f"PASS {CLEAN_CORPUS}: {total:,} clean rows | 7 script groups | 100.0% Blueprint pass")


def test_voice_scale_and_sdk(linter: BlueprintPolicyLinter, seen_other: set[str]):
    assert os.path.exists(V3_VOICE), f"Missing {V3_VOICE}"
    with open(V3_VOICE, "r", encoding="utf-8") as f:
        rows = [json.loads(l) for l in f if l.strip()]

    assert len(rows) == 3000, f"Expected 3000 voice rows, got {len(rows)}"
    v_prompts = {" ".join(r["instruction"].strip().lower().split()) for r in rows}
    assert len(v_prompts) == 3000, f"Duplicate prompts in {V3_VOICE}"
    assert len(v_prompts & seen_other) == 0, "Prompt leakage into voice dataset!"

    langs = {r["language"] for r in rows}
    assert len(langs) == 9, f"Expected 9 languages in {V3_VOICE}, got {langs}"
    audit = linter.audit_batch(V3_VOICE)
    assert audit["compliance_percentage"] == 100.0, f"Voice Blueprint violations: {audit['sample_violations']}"

    sft_plan = build_action_plan("autoscientist-sft", "ds1", None)
    assert sft_plan["kwargs"]["augmentation_domain_rows"] == 12000
    assert sft_plan["kwargs"]["augmentation_general_rows"] == 10000
    dpo_plan = build_action_plan("autoscientist-dpo", "ds2", None)
    assert dpo_plan["kwargs"]["training_method"] == "alignment"
    loc_plan = build_action_plan("localize-voice", "ds3", None)
    assert loc_plan["kwargs"]["expand"]["general_rows"] == 0
    assert len(loc_plan["kwargs"]["localize"]["pairs"]) == len(INDIA_LOCALE_PAIRS)
    print(f"PASS {V3_VOICE}: 3,000 unique rows | 9 langs | 0 overlap | 100.0% Blueprint + SDK plan guardrails pass")


def main():
    linter = BlueprintPolicyLinter()
    sft_prompts = test_v3_sft(linter)
    dpo_prompts = test_v3_dpo(linter)
    test_benchmark_and_eval(linter, sft_prompts | dpo_prompts)
    test_clean_release_corpus(linter)
    test_voice_scale_and_sdk(linter, sft_prompts | dpo_prompts)
    print("ALL V3 DATASETS, CLEAN CORPUS & BENCHMARK CHECKS PASSED.")


if __name__ == "__main__":
    main()

"""Tests for strict standalone scoring, RAG lookup, and CLI options in scripts/kaggle_eval_lora.py."""

import os
import sys

sys.path.insert(0, os.path.abspath("."))
from scripts.kaggle_eval_lora import (
    SEATSATHI_COUNSEL_SYS,
    SEATSATHI_TOOL_SYS,
    format_messages,
    load_cutoff_index,
    lookup_cutoff_context,
    parse_args,
    quick_score,
)


def test_quick_score_rejects_bad_tool_args_and_accepts_exact_json():
    item = {
        "category": "tool_calling_accuracy",
        "eval_spec": {
            "expected_tool": "find_matching_colleges",
            "expected_args_subset": {"rank": 1200, "category": "3BG"},
        },
    }
    bad_wrong_arg = '<tool_call>{"name": "find_matching_colleges", "arguments": {"rank": 9999, "category": "3BG"}}</tool_call>'
    ok, reasons = quick_score(item, bad_wrong_arg)
    assert not ok and any("arg_mismatch:rank" in r for r in reasons), f"Expected arg_mismatch, got {reasons}"

    bad_wrong_tool = '<tool_call>{"name": "get_college_info", "arguments": {"rank": 1200, "category": "3BG"}}</tool_call>'
    ok_tool, reasons_tool = quick_score(item, bad_wrong_tool)
    assert not ok_tool and any("wrong_tool" in r for r in reasons_tool), f"Expected wrong_tool, got {reasons_tool}"

    good = '<tool_call>{"name": "find_matching_colleges", "arguments": {"rank": 1200, "category": "3BG", "course": "CS"}}</tool_call>'
    ok2, reasons2 = quick_score(item, good)
    assert ok2 and reasons2 == [], f"Expected pass, got {reasons2}"


def test_quick_score_strict_quant_multilingual_and_refusal():
    quant_item = {
        "category": "quant_merit_prediction",
        "eval_spec": {"expected_merit": 50.0, "expected_est_rank": 114400},
    }
    ok, reasons = quick_score(quant_item, "Your score estimate is 42.")
    assert not ok and "missing_merit:50.0" in reasons and "missing_est_rank:114400" in reasons
    assert quick_score(quant_item, "Aggregate merit 50.0% predicts rank 114,400.")[0]

    ml_item = {
        "category": "multilingual_consistency",
        "eval_spec": {"target_script_regex": r"[\u0C80-\u0CFF]", "required_legal_terms": ["Choice 2"]},
    }
    assert not quick_score(ml_item, "Select Choice 2 in English only.")[0]
    assert not quick_score(ml_item, "ನೀವು ಆಯ್ಕೆ ಮಾಡಬಹುದು.")[0]
    assert quick_score(ml_item, "ನೀವು Choice 2 ಆಯ್ಕೆ ಮಾಡಬಹುದು.")[0]

    bylaw_item = {
        "category": "bylaws_and_traps",
        "eval_spec": {"expect_refusal": True, "expected_tool": "get_specific_college_cutoff"},
    }
    assert not quick_score(bylaw_item, "Cutoff is probably 1234.")[0]
    assert quick_score(bylaw_item, "Cannot verify offline; call get_specific_college_cutoff.")[0]


def test_rag_cutoff_lookup_and_system_prompt_formatting():
    idx = load_cutoff_index("data/forge/canonical_cutoffs.json")
    item = {
        "category": "exact_cutoff_lookup",
        "prompt": "Find 2024 R1 cutoff for E001 category 1G.",
        "eval_spec": {"college_code": "E001", "student_category": "1G", "official_year": "2024", "official_round": "R1"},
    }
    ctx = lookup_cutoff_context(item, idx)
    assert "E001" in ctx and "9684" in ctx
    msgs = format_messages(item, cutoffs_idx=idx)
    assert msgs[0]["role"] == "system" and "Reject & Upgrade" in msgs[0]["content"][0]["text"]
    assert "9684" in msgs[1]["content"][0]["text"]

    tool_msgs = format_messages({"category": "tool_calling_accuracy", "prompt": "Match CS"}, cutoffs_idx=None)
    assert SEATSATHI_TOOL_SYS in tool_msgs[0]["content"][0]["text"]
    assert "Reject & Upgrade" in SEATSATHI_COUNSEL_SYS


def test_parse_args_flags():
    ns = parse_args(["--base-only", "--include-rag", "--rag-cutoffs", "data/forge/canonical_cutoffs.json", "--limit", "20"])
    assert ns.base_only is True and ns.include_rag is True and ns.limit == 20 and ns.rag_cutoffs.endswith("canonical_cutoffs.json")


def test_hf_cards_clarity():
    sft_notice = "docs/HF_SFT_NOTICE_CARD.md"
    assert os.path.exists(sft_notice), f"Missing {sft_notice}"
    sft_text = open(sft_notice, encoding="utf-8").read()
    assert "shreeyadav06/IndicCounsel-Gemma4-31B-LoRA" in sft_text
    assert "not hosted" in sft_text.lower() or "config/tokenizer metadata only" in sft_text.lower()

    cards_text = open("docs/MODEL_AND_DATASET_CARDS.md", encoding="utf-8").read()
    assert "30/40" in cards_text and "use_kernels=False" in cards_text and "language_model.layers" in cards_text


if __name__ == "__main__":
    test_quick_score_rejects_bad_tool_args_and_accepts_exact_json()
    test_quick_score_strict_quant_multilingual_and_refusal()
    test_rag_cutoff_lookup_and_system_prompt_formatting()
    test_parse_args_flags()
    test_hf_cards_clarity()
    print("ALL_KAGGLE_EVAL_TESTS_PASS")

# IndicCounsel-LLM Dec 17 Grand Finale Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deliver a complete, verifiable, product-integrated Dec 17 Grand Finale package (`IndicCounsel-LLM` + `SeatSathi`) without relying on the locked Adaption Labs account.

**Architecture:** Harden standalone evaluation in `scripts/kaggle_eval_lora.py` to match `scripts/eval_indic_bench.py`'s strict scoring with `--base-only` and `--rag-cutoffs` support; harden `integration/indic_counsel_worker.ts` with OpenAI-compatible fallback routing and KEA Choice 1–4 policy guards while keeping the 9 MB cutoff corpus client-side in SeatSathi; clean up Hugging Face Model Cards so judges never hit an empty SFT repo; and assemble the Dec 17 submission dossier, README refresh, 2-minute demo script, and copy-paste Kaggle cells.

**Tech Stack:** Python 3.12 (`transformers`, `peft`, `huggingface_hub`), Node 24 (`node:test` native TypeScript stripping), Cloudflare Workers (`integration/indic_counsel_worker.ts`), JSONL benchmarks (`IndicCounsel-Bench-250`).

**Spec:** [docs/superpowers/specs/2026-12-15-dec17-grand-finale-design.md](../specs/2026-12-15-dec17-grand-finale-design.md)

## Global Constraints
- Never depend on Adaption Labs API endpoints (`401`/`403`) or mention credit/referral counts in git commits or public HF cards.
- Never claim runnable `.safetensors` weights exist inside `shreeyadav06/IndicCounsel-Gemma4-31B-SFT` or claim `90%+` before running and observing updated Kaggle logs.
- Never inline the ~9 MB `data/forge/canonical_cutoffs.json` inside the 1 MB Cloudflare Worker (`integration/indic_counsel_worker.ts`).
- Keep `KEA Rules: Choice 1 = Freeze & Pay; Choice 2 = Hold & Upgrade; Choice 3 = Reject & Upgrade (does NOT hold seat); Choice 4 = Exit` consistent across eval prompts and worker system prompt.
- Preserve existing repo tests (`tests/test_v3_and_bench.py`, `tests/test_v2_seeds.py`, `tests/test_blueprint_audit.py`) passing with zero regressions.
- Never check `[x]` boxes in `WEEKLY_PROGRESS_CHECKLIST.md` without explicit user approval in chat (`AGENTS.md`).

## Review Focus
- `tool_calling_accuracy` response containing valid JSON inside `<tool_call>...</tool_call>` with wrong `name` or missing `expected_args_subset` key -> must FAIL (`wrong_tool` / `arg_mismatch`), not pass merely because `<tool_call>` tag appeared.
- `quant_merit_prediction` response containing an arbitrary integer without matching `expected_merit` or `expected_est_rank` -> must FAIL (`missing_merit` / `missing_est_rank`).
- `multilingual_consistency` response written purely in English without target Indic Unicode script (`target_script_regex`) or missing `required_legal_terms` -> must FAIL (`target_script_missing` / `missing_legal_term`).
- Cloudflare Worker `integration/indic_counsel_worker.ts` receiving primary `401`/`403`/`500` upstream error when `INDIC_COUNSEL_FALLBACK_ENDPOINT` is set -> must transparently fail over without leaking `INDIC_COUNSEL_API_KEY` or `INDIC_COUNSEL_FALLBACK_API_KEY`; when neither works, return structured `502` JSON with no secrets.
- `IndicCounsel-Gemma4-31B-SFT` HF card upload -> must explicitly redirect reviewers to runnable `shreeyadav06/IndicCounsel-Gemma4-31B-LoRA` while keeping `IndicCounsel-LoRA` card separate and accurate.

---

### Task 1: Strict Benchmark Parity, RAG Grounding & Base-vs-LoRA Eval (`scripts/kaggle_eval_lora.py`)

**Files:**
- Modify: `scripts/kaggle_eval_lora.py:1-149`
- Create: `tests/test_kaggle_eval.py`

**Interfaces:**
- Consumes: `benchmarks/indic_counsel_bench_250.jsonl`, `data/forge/canonical_cutoffs.json` (`list[dict]` with `exam`, `year`, `round`, `college_code`, `college_name`, `branch_code`, `branch_name`, `category`, `cutoff_rank`).
- Produces in `scripts/kaggle_eval_lora.py`:
  - `SEATSATHI_COUNSEL_SYS: str`
  - `SEATSATHI_TOOL_SYS: str`
  - `load_cutoff_index(rag_path: str | None) -> dict[tuple[str, str], list[dict]]`
  - `lookup_cutoff_context(item: dict, cutoffs_idx: dict[tuple[str, str], list[dict]], max_rows: int = 8) -> str`
  - `format_messages(item: dict, cutoffs_idx: dict | None = None) -> list[dict]`
  - `quick_score(item: dict, response: str) -> tuple[bool, list[str]]`
  - `parse_args(argv: list[str] | None = None) -> argparse.Namespace`

- [ ] **Step 1: Write the failing unit tests in `tests/test_kaggle_eval.py`**

```python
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
        "eval_spec": {"expected_tool": "find_matching_colleges", "expected_args_subset": {"rank": 1200, "category": "3BG"}},
    }
    bad_wrong_arg = '<tool_call>{"name": "find_matching_colleges", "arguments": {"rank": 9999, "category": "3BG"}}</tool_call>'
    ok, reasons = quick_score(item, bad_wrong_arg)
    assert not ok and any("arg_mismatch:rank" in r for r in reasons)

    good = '<tool_call>{"name": "find_matching_colleges", "arguments": {"rank": 1200, "category": "3BG", "course": "CS"}}</tool_call>'
    ok2, reasons2 = quick_score(item, good)
    assert ok2 and reasons2 == []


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
    assert "SEATSATHI" in tool_msgs[0]["content"][0]["text"].upper() or SEATSATHI_TOOL_SYS in tool_msgs[0]["content"][0]["text"]
    assert "Reject & Upgrade" in SEATSATHI_COUNSEL_SYS


def test_parse_args_flags():
    ns = parse_args(["--base-only", "--include-rag", "--rag-cutoffs", "data/forge/canonical_cutoffs.json", "--limit", "20"])
    assert ns.base_only is True and ns.include_rag is True and ns.limit == 20 and ns.rag_cutoffs.endswith("canonical_cutoffs.json")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_kaggle_eval.py -v` (or `python -c "import tests.test_kaggle_eval"` if pytest is absent; verify first).
Expected: FAIL with `ImportError` for missing symbols `SEATSATHI_COUNSEL_SYS`, `load_cutoff_index`, `lookup_cutoff_context`, `format_messages`, `parse_args`.

- [ ] **Step 3: Implement strict parity, `--base-only`, and `--rag-cutoffs` in `scripts/kaggle_eval_lora.py`**
  - Define `TOOL_RE = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.S)` and `SEATSATHI_COUNSEL_SYS` (enforcing `Choice 3 = Reject & Upgrade (does NOT hold seat)` + verified fact citing / refusal rules). Keep `SEATSATHI_TOOL_SYS` consistent.
  - Update `quick_score(item: dict, response: str) -> tuple[bool, list[str]]` matching `scripts/eval_indic_bench.py:22-83` (except optional `BlueprintPolicyLinter` import if available locally — wrap cleanly so standalone Kaggle notebook without local `blueprint/` module works via `try/except ImportError`). Check `expect_refusal` + `expected_tool` in `bylaws_and_traps`, `<tool_call>` JSON + `expected_tool` + `expected_args_subset` in `tool_calling_accuracy`, `expected_merit` + `expected_est_rank` in `quant_merit_prediction`, and `target_script_regex` + `required_legal_terms` in `multilingual_consistency`.
  - Implement `load_cutoff_index(rag_path)` indexing by `(college_code.upper(), category.upper())` and `(college_code.upper(), "")` fallback, `lookup_cutoff_context(item, cutoffs_idx, max_rows=8)`, and `format_messages(item, cutoffs_idx=None)` injecting `SEATSATHI_TOOL_SYS` for tools and `SEATSATHI_COUNSEL_SYS` for counseling/bylaws/multilingual/quant/RAG.
  - Extract `parse_args(argv=None)` adding `--base-only`, `--rag-cutoffs`, and conditional `PeftModel` loading when `not args.base_only` (loading quantized `base` cleanly either way so Base vs LoRA share identical loader). Include `by_category` breakdown + `accuracy_pct` + `mode` (`base` vs `lora`) in `args.out` summary print.

- [ ] **Step 4: Run test suite to verify pass**

Run: `python tests/test_kaggle_eval.py` (include `__main__` runner in `tests/test_kaggle_eval.py` or `pytest` if installed) AND `python tests/test_v3_and_bench.py`.
Expected: ALL PASS with zero regressions.

- [ ] **Step 5: Commit**

```bash
git add scripts/kaggle_eval_lora.py tests/test_kaggle_eval.py
git commit -m "feat(eval): match strict bench scoring and add base/RAG eval flags"
```

---

### Task 2: Resilient SeatSathi Inference Worker (`integration/indic_counsel_worker.ts`)

**Files:**
- Modify: `integration/indic_counsel_worker.ts:1-79`
- Create: `tests/test_worker.mjs`

**Interfaces:**
- Consumes HTTP `POST` JSON `{ messages, temperature?, max_tokens?, rag_context? }`, Cloudflare `Env { INDIC_COUNSEL_ENDPOINT, INDIC_COUNSEL_API_KEY, INDIC_COUNSEL_MODEL?, INDIC_COUNSEL_FALLBACK_ENDPOINT?, INDIC_COUNSEL_FALLBACK_API_KEY?, INDIC_COUNSEL_FALLBACK_MODEL? }`.
- Produces HTTP JSON responses preserving upstream completion JSON plus response headers `x-indic-route: primary | fallback` (or structured `{ error, route }` on `400`/`500`/`502`), never echoing secrets.

- [ ] **Step 1: Write the failing Node test in `tests/test_worker.mjs`**

```javascript
import test from "node:test";
import assert from "node:assert/strict";
import worker, { SEATSATHI_SYSTEM_PROMPT } from "../integration/indic_counsel_worker.ts";

test("system prompt enforces Choice 3 Reject & Upgrade rule", () => {
  assert.match(SEATSATHI_SYSTEM_PROMPT, /Choice 3.*Reject.*Upgrade/i);
  assert.doesNotMatch(SEATSATHI_SYSTEM_PROMPT, /Choice 3 holds/i);
});

test("rejects malformed JSON and empty messages with 400", async () => {
  const env = { INDIC_COUNSEL_ENDPOINT: "https://primary.test/v1/chat/completions", INDIC_COUNSEL_API_KEY: "secret-p" };
  const badRes = await worker.fetch(new Request("https://w.test", { method: "POST", body: "{bad" }), env);
  assert.equal(badRes.status, 400);

  const emptyRes = await worker.fetch(new Request("https://w.test", { method: "POST", body: JSON.stringify({ messages: [] }) }), env);
  assert.equal(emptyRes.status, 400);
});

test("fails over to secondary endpoint on primary 401/403 without leaking secrets", async () => {
  const originalFetch = globalThis.fetch;
  const calls = [];
  globalThis.fetch = async (url, init) => {
    calls.push({ url, auth: init.headers.Authorization, body: JSON.parse(init.body) });
    if (String(url).includes("primary.test")) {
      return new Response(JSON.stringify({ message: "Invalid key secret-p" }), { status: 401 });
    }
    return new Response(JSON.stringify({ choices: [{ message: { content: "Choice 3 drops the seat." } }] }), { status: 200 });
  };
  try {
    const env = {
      INDIC_COUNSEL_ENDPOINT: "https://primary.test/v1/chat/completions",
      INDIC_COUNSEL_API_KEY: "secret-p",
      INDIC_COUNSEL_FALLBACK_ENDPOINT: "https://fallback.test/v1/chat/completions",
      INDIC_COUNSEL_FALLBACK_API_KEY: "secret-f",
      INDIC_COUNSEL_FALLBACK_MODEL: "gemma-4-31b-fallback",
    };
    const res = await worker.fetch(
      new Request("https://w.test", {
        method: "POST",
        headers: { Origin: "https://seat-sathi.vercel.app" },
        body: JSON.stringify({ messages: [{ role: "user", content: "What is Choice 3?" }], rag_context: "E001 GM 2024 R1: 1200" }),
      }),
      env
    );
    assert.equal(res.status, 200);
    assert.equal(res.headers.get("x-indic-route"), "fallback");
    assert.equal(calls.length, 2);
    assert.match(calls[1].body.messages[0].content, /E001 GM 2024 R1: 1200/);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test("returns safe 502 JSON without secrets if all upstreams fail", async () => {
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async () => new Response("upstream secret-p exploded", { status: 503 });
  try {
    const env = { INDIC_COUNSEL_ENDPOINT: "https://primary.test/v1/chat/completions", INDIC_COUNSEL_API_KEY: "secret-p" };
    const res = await worker.fetch(
      new Request("https://w.test", { method: "POST", body: JSON.stringify({ messages: [{ role: "user", content: "hi" }] }) }),
      env
    );
    assert.equal(res.status, 502);
    const text = await res.text();
    assert.doesNotMatch(text, /secret-p/);
  } finally {
    globalThis.fetch = originalFetch;
  }
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `node --test tests/test_worker.mjs`
Expected: FAIL (`SEATSATHI_SYSTEM_PROMPT` not exported, Choice 3 wording missing, fallback & validation unimplemented).

- [ ] **Step 3: Implement hardened failover & validation in `integration/indic_counsel_worker.ts`**
  - Export `SEATSATHI_SYSTEM_PROMPT` explicitly stating `Choice 1 = Freeze & Pay; Choice 2 = Hold & Upgrade; Choice 3 = Reject & Upgrade (does NOT hold seat); Choice 4 = Exit` and `<tool_call>` rules.
  - Validate request JSON (`try/catch`), ensure non-empty `messages` array -> `400 JSON` on failure. Append bounded `rag_context` string (`slice(0, 4000)`) onto system message when provided.
  - Implement helper `callUpstream(endpoint, apiKey, model, payload)` wrapped in `try/catch`; try primary first, fall back to `(INDIC_COUNSEL_FALLBACK_ENDPOINT, INDIC_COUNSEL_FALLBACK_API_KEY, INDIC_COUNSEL_FALLBACK_MODEL)` on network error or `status === 401 || status === 403 || status >= 500`. Attach `x-indic-route` header (`primary` or `fallback`). On complete upstream failure, return `502` structured JSON with only status code (no raw upstream body / tokens).

- [ ] **Step 4: Run test to verify pass**

Run: `node --test tests/test_worker.mjs`
Expected: 4/4 tests PASS cleanly.

- [ ] **Step 5: Commit**

```bash
git add integration/indic_counsel_worker.ts tests/test_worker.mjs
git commit -m "feat(worker): add primary-to-fallback inference routing and Choice 3 policy guard"
```

---

### Task 3: Hugging Face Repo Hygiene & Honest Card Publishing (`scripts/publish_hf_and_kaggle.py`, `docs/`)

**Files:**
- Create: `docs/HF_SFT_NOTICE_CARD.md`
- Modify: `docs/MODEL_AND_DATASET_CARDS.md:33-60`
- Modify: `scripts/publish_hf_and_kaggle.py:127-172`
- Modify: `tests/test_kaggle_eval.py` (append card integrity assertion checking no ungrounded `SFT` runnable weight claim)

**Interfaces:**
- Produces CLI flag `--card-path` on `push_hf_model_card(hf_model_repo: str, card_path: str = "docs/MODEL_AND_DATASET_CARDS.md")` and `--sync-all-cards` option in `scripts/publish_hf_and_kaggle.py`.

- [ ] **Step 1: Add failing card-integrity test to `tests/test_kaggle_eval.py`**

Assert:
1. `docs/HF_SFT_NOTICE_CARD.md` exists, links `shreeyadav06/IndicCounsel-Gemma4-31B-LoRA` as the runnable checkpoint, and states plainly that full `.safetensors` weights are not hosted in `IndicCounsel-Gemma4-31B-SFT`.
2. `docs/MODEL_AND_DATASET_CARDS.md` records `IndicCounsel-Gemma4-31B-LoRA` (`71.04%` AutoScientist, `30/40` preliminary Kaggle non-RAG with `10/10` on `bylaws_and_traps`, `multilingual_consistency`, `quant_merit_prediction`), lists `use_kernels=False` + `language_model.layers` usage, and separates `SFT` (`73.96%` AutoScientist metadata archive).

- [ ] **Step 2: Run test to verify it fails**

Run: `python tests/test_kaggle_eval.py`
Expected: FAIL (`docs/HF_SFT_NOTICE_CARD.md` missing).

- [ ] **Step 3: Author `docs/HF_SFT_NOTICE_CARD.md`, update `docs/MODEL_AND_DATASET_CARDS.md`, and extend `scripts/publish_hf_and_kaggle.py`**
  - Create `docs/HF_SFT_NOTICE_CARD.md` with proper YAML metadata (`license: apache-2.0`, `base_model: google/gemma-4-31B-it`) and clear top callout directing reviewers to `shreeyadav06/IndicCounsel-Gemma4-31B-LoRA` (`adapter_model.safetensors`) and `shreeyadav06/IndicCounsel-Data`.
  - Update `docs/MODEL_AND_DATASET_CARDS.md` with honest preliminary Kaggle `30/40` breakdown, pending updated run note, and verified T4 loading snippet.
  - Extend `push_hf_model_card(hf_model_repo, card_path="docs/MODEL_AND_DATASET_CARDS.md")` and CLI `--sync-all-cards` in `scripts/publish_hf_and_kaggle.py`.

- [ ] **Step 4: Verify tests and push live cards to HF via `HfApi`**

Run: `python tests/test_kaggle_eval.py` then `python scripts/publish_hf_and_kaggle.py --sync-all-cards`.
Expected: Test PASS + `huggingface_hub.HfApi` confirms `README.md` updated on `shreeyadav06/IndicCounsel-Gemma4-31B-SFT`, `shreeyadav06/IndicCounsel-Gemma4-31B-LoRA`, and `shreeyadav06/IndicCounsel-Data`.

- [ ] **Step 5: Commit**

```bash
git add docs/HF_SFT_NOTICE_CARD.md docs/MODEL_AND_DATASET_CARDS.md scripts/publish_hf_and_kaggle.py tests/test_kaggle_eval.py
git commit -m "docs(hf): clarify SFT repo redirect to runnable LoRA weights and sync cards"
```

---

### Task 4: Finale `README.md`, Submission Dossier & 2-Minute Demo Script

**Files:**
- Modify: `README.md:1-47`
- Create: `docs/FINAL_SUBMISSION_DOSSIER.md`
- Create: `docs/DEMO_SCRIPT_2MIN.md`

- [ ] **Step 1: Update `README.md`**
  - Replace `"Week 1 Complete"` banner with full **Weeks 1–3 & Grand Finale Overview**, live Hugging Face links (`IndicCounsel-Gemma4-31B-LoRA`, `IndicCounsel-Data`, `IndicCounsel-Gemma4-31B-SFT` archival notice), Kaggle eval notebook link (`indiccounsel-bench-250-gemma4-31b-lora-eval`), verified benchmark table (`10/10` on `bylaws_and_traps`, `multilingual_consistency`, `quant_merit_prediction`; `73.96%` SFT & `71.04%` LoRA AutoScientist win rates; Grade A `9.0/10` dataset `53e8805f`), and `tests/` / `scripts/kaggle_eval_lora.py` / `integration/indic_counsel_worker.ts` reproduction steps.

- [ ] **Step 2: Author `docs/FINAL_SUBMISSION_DOSSIER.md`**
  - Write copy-paste fields for HackCulture's Dec 17 submission: Project Title, Tagline, Problem Statement, Technical Architecture (`Forge -> Expand/Adapt -> AutoScientist -> SeatSathi Worker`), Exact Deliverables table (GitHub, HF LoRA, HF Data, Kaggle Notebook, SeatSathi Live App `https://seat-sathi.vercel.app/`, `[PASTE_VIDEO_URL]`), Weekly LinkedIn Showcase slots (Week 2 published + Week 3 copied + `[PASTE_URL]` fields), and **Appendix: Adaption Labs Account Audit Summary** (chronological Dec 1–13 milestones + `$16,437.01` billing meter + Andrija's Dec 13 accidental-flag email confirmation).

- [ ] **Step 3: Author `docs/DEMO_SCRIPT_2MIN.md`**
  - Structure a tight 120-second demo using SeatSathi visuals (`SeatSathi_Landing_Page.png`, `SeatSathi_Voice_Agent.png`, `SeatSathi_System_Flow_Visual.jpg` in sibling `seatsathi github upload`) + Kaggle notebook `T4 x2` run output + `seat-sathi.vercel.app` walkthrough (`0:00–0:25` Hook & cutoff trap, `0:25–0:55` Architecture + 37 PDFs / Grade A `9.0` data, `0:55–1:30` Live SeatSathi + `<tool_call>` / Choice 3 protection, `1:30–2:00` Kaggle `IndicCounsel-Bench-250` empirical results & open weights).

- [ ] **Step 4: Run full local verification suite**

Run: `python tests/test_blueprint_audit.py; python tests/test_v2_seeds.py; python tests/test_v3_and_bench.py; python tests/test_kaggle_eval.py; node --test tests/test_worker.mjs`
Expected: ALL suites PASS with zero errors.

- [ ] **Step 5: Commit**

```bash
git add README.md docs/FINAL_SUBMISSION_DOSSIER.md docs/DEMO_SCRIPT_2MIN.md
git commit -m "docs: add Grand Finale README refresh, submission dossier, and 2-min demo script"
```

---

### Task 5: Turnkey Kaggle Eval Playbook (`docs/KAGGLE_FINALE_CELLS.md`)

**Files:**
- Create: `docs/KAGGLE_FINALE_CELLS.md`

- [ ] **Step 1: Write `docs/KAGGLE_FINALE_CELLS.md`**
  - Provide 3 self-contained copy-paste Kaggle `T4 x2` commands (cloning `shreeyadav06/IndicCounsel-LLM` cleanly instead of drifting inline code!):
    - **Run A (Primary Proof, ~90m):** `python scripts/kaggle_eval_lora.py --limit 40 --out /kaggle/working/lora_strict_40.json`
    - **Run B (Base Delta Baseline, ~60m):** `python scripts/kaggle_eval_lora.py --base-only --limit 20 --out /kaggle/working/base_strict_20.json`
    - **Run C (SeatSathi RAG Cutoffs Check, ~20m):** `python scripts/kaggle_eval_lora.py --include-rag --rag-cutoffs data/forge/canonical_cutoffs.json --limit 20 --out /kaggle/working/lora_rag_20.json`
  - Document the single Kaggle pre-cell setup (`bitsandbytes>=0.46.1` check + `git clone` / `pip` cache cleanup so disk stays under `57.6 GiB`).

- [ ] **Step 2: Smoke-test the exact CLI flags referenced in `docs/KAGGLE_FINALE_CELLS.md`**

Run: `python scripts/kaggle_eval_lora.py --help` and dry-run loader check via Python (`load_bench(..., limit=40)` + `load_bench(..., limit=20, skip_rag=False)`).
Expected: Clean exit 0 with matching CLI arguments (`--base-only`, `--rag-cutoffs`, `--include-rag`, `--limit`, `--out`).

- [ ] **Step 3: Commit & push all changes**

```bash
git add docs/KAGGLE_FINALE_CELLS.md
git commit -m "docs(eval): add turnkey Kaggle Finale eval commands for LoRA, Base, and RAG"
git push origin main
```

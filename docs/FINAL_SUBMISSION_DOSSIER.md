# IndicCounsel-LLM: Dec 17 Grand Finale Submission Dossier

> Ready-to-copy submission packet for **HackCulture x Adaption Labs — Adaptive Intelligence Challenge** (`Deadline: Dec 17, 2026`).

---

## 1. Copy-Paste Project Summary

**Project Name:** `IndicCounsel-LLM` (Domain-Adapted Counseling Brain for **SeatSathi**)  
**Tagline:** Open-weights 31B Indian admissions counselor with verified 37-PDF cutoff grounding, KEA Choice 1–4 policy enforcement, and 9-language support.

### Problem Statement
Every year, millions of Indian students and families face chaotic KCET, COMEDK, JEE (JoSAA/CSAB), and NEET UG (MCC) seat allocation cycles. Generic LLMs hallucinate historical closing ranks, confuse state/all-India quotas (`GM`, `2AG/2AK/2AR`, `3BG`, `SNQ`, `371J HKR`), or give wrong seat-choice advice (telling a candidate that KEA Choice 3 retains a seat when Choice 3 rejects it).

### Solution & Technical Architecture
`IndicCounsel-LLM` replaces opaque monolithic APIs for **SeatSathi** (`https://seat-sathi.vercel.app/`) across four layers:
1. **Verified PDF & Cutoff Corpus (`scripts/forge_pipeline.py`):** Parsed 37 official exam PDFs into `30,301` canonical cutoff records (`data/forge/canonical_cutoffs.json`) and a policy linter (`blueprint/policy_linter.py`) passing `100.0%` across `11,000+` synthesized SFT and `12,000` DPO records.
2. **Adaptive Data & AutoScientist Co-Optimization (Adaption Labs):** Scaled clean datasets (`v3_indic_counsel_sft_1500`, `v5_apex_1500_sft`, `v3_dpo_12k_seat_sathi`, `v3_voice_9lang_3000`) and upgraded `indic_counsel_invent_testing_5000` to **Grade A (`9.0/10`, `33rd` percentile)** via reasoning traces, deduplication, and domain blueprints (`53e8805f`). Best AutoScientist models on `google/gemma-4-31B-it` achieved **`73.96%` (Full SFT)** and **`71.04%` (LoRA)**.
3. **Open-Weights Release & Standalone Evaluation (`scripts/kaggle_eval_lora.py`):** Published `shreeyadav06/IndicCounsel-Gemma4-31B-LoRA` (`adapter_model.safetensors`) and 7 datasets (`shreeyadav06/IndicCounsel-Data`), evaluated in 4-bit on Kaggle `GPU T4 x2` against the 250-item zero-overlap `IndicCounsel-Bench-250`.
4. **Resilient SeatSathi Proxy (`integration/indic_counsel_worker.ts`):** OpenAI-compatible Cloudflare Worker supporting client-side SeatSathi cutoff RAG (`canonical_cutoffs.json` / `collegeData.json`), strict `<tool_call>` schemas, KEA Choice 1–4 guardrails, and primary-to-fallback routing.

---

## 2. Deliverables & Verified Links

| Deliverable | URL / Path | Notes |
|---|---|---|
| **GitHub Repository** | `https://github.com/shreeyadav06/IndicCounsel-LLM` | Complete code, PDFs corpus, Forge scripts, Blueprint linter, Worker & tests |
| **Runnable LoRA Weights (HF)** | `https://huggingface.co/shreeyadav06/IndicCounsel-Gemma4-31B-LoRA` | Complete `adapter_model.safetensors` + tokenizer (`71.04%` AutoScientist LoRA) |
| **Open Datasets & Bench (HF)** | `https://huggingface.co/datasets/shreeyadav06/IndicCounsel-Data` | 7 JSONL files (`v3/v5` SFT, `12k` DPO, `3k` 9-lang voice, `26.3k` clean corpus, `250`-item bench) |
| **SFT Metadata Archive (HF)** | `https://huggingface.co/shreeyadav06/IndicCounsel-Gemma4-31B-SFT` | Config/tokenizer metadata archive for `d7264e8f` (`73.96%` SFT; points to runnable LoRA) |
| **Kaggle Dataset (Public)** | `https://www.kaggle.com/datasets/shreehehe/indiccounsel-data-and-indiccounsel-bench-250` | All 7 IndicCounsel JSONLs + `IndicCounsel-Bench-250` (`Apache 2.0`) |
| **Kaggle Evaluation Notebook** | `https://www.kaggle.com/code/shreehehe/indiccounsel-bench-250-gemma4-31b-lora-eval` | Public 4-bit `GPU T4 x2` evaluation runner (`IndicCounsel-Bench-250`) |
| **SeatSathi Live App** | `https://seat-sathi.vercel.app/` | Production Indian admissions UI (`github.com/shreeyadav06/seatsathi`) |
| **2-Min Walkthrough Video** | `[PASTE_YOUTUBE_OR_LOOM_URL]` | Record following [docs/DEMO_SCRIPT_2MIN.md](DEMO_SCRIPT_2MIN.md) |
| **Week 1 LinkedIn Post** | `[PASTE_WEEK1_LINKEDIN_URL]` | Optional / if posted |
| **Week 2 LinkedIn Post** | `[PASTE_WEEK2_LINKEDIN_URL]` | Published Dec 05 (`+51.6%` KCET & `+50.3%` QA AutoScientist results) |
| **Week 3 / Finale LinkedIn Post** | `[PASTE_WEEK3_LINKEDIN_URL]` | Drafted & formatted (`Grade A 9.0/10`, HF release, Kaggle `T4 x2` eval) |

---

## 3. Verified Empirical Metrics

| Benchmark / Metric | Result | Condition / Verification |
|---|---|---|
| **Blueprint Zero-Hallucination Audit (`test_blueprint_audit.py`)** | **`100.0%`** (`11,000/11,000`) | Deterministic policy check across `multiscenario_expand_dataset.jsonl` |
| **V3 SFT + 12K DPO + Bench Oracle (`test_v3_and_bench.py`)** | **`100.0%`** (`250/250` oracle) | `0` train-test overlap; verified across 9 languages & 5 bench categories |
| **Adaption Dataset Evaluation (`53e8805f`)** | **Grade A (`9.0/10`)** | `33.0%` percentile after adding `reasoning_traces` + `prompt_rephrase` + `deduplication` + blueprint |
| **AutoScientist `Full SFT` (`d7264e8f`)** | **`73.96%` win rate** | `google/gemma-4-31B-it` (`4/4` iters) on `v3_indic_counsel_sft_1500` |
| **AutoScientist `Full SFT` (`b09b86e4`)** | **`73.67%` win rate** | `google/gemma-4-31B-it` on `v5_apex_1500_sft` |
| **AutoScientist `LoRA` (`aa57627d` — published HF)** | **`71.04%` win rate** | `google/gemma-4-31B-it` (`5/5` iters); weights mirrored on Hugging Face |
| **Base `gemma-4-31b-it` (`exact_cutoff_lookup`, 25 items)** | **`0/25 (0.0%)`** | Unassisted closed-book baseline without RAG lookup (`scripts/eval_indic_bench.py`) |
| **Kaggle `T4 x2` 4-bit LoRA (`version #3`, 40 non-RAG items)** | **`30/40 (75.0%)`** | `10/10` `bylaws_and_traps`, `10/10` `multilingual_consistency`, `10/10` `quant_merit_prediction`, `0/10` `tool_calling_accuracy` (pre-schema fix `0f4fc76`) |
| **Kaggle `T4 x2` Strict Re-Run (`Run A` + `Base Delta`)** | `[UPDATE_AFTER_RUN_A_AND_B]` | Use commands in [docs/KAGGLE_FINALE_CELLS.md](KAGGLE_FINALE_CELLS.md) |

---

## 4. Appendix: Adaption Labs Account Audit Timeline (Weeks 1–3)

Include this factual note if organizers cross-check cloud run IDs from Weeks 1–3:
- **Account:** Shree Yadav (`shreehehe7@gmail.com`, User ID: `296ae0ae-f6c4-47ff-a2f9-47eef0691180`)
- **Verified Cloud Spend & Runs:** `$16,437.01` total Dec 1–31 compute meter documented with screenshots in [CREDIT_LEDGER.md](../CREDIT_LEDGER.md), including Grade A (`9.0`) adapted dataset `53e8805f`, `73.96%` SFT (`d7264e8f`), `73.67%` SFT (`b09b86e4`), and `71.04%` LoRA (`aa57627d`).
- **Dec 13 Infrastructure Incident:** Dashboard began returning HTTP `403` (*"User account is scheduled for deletion"*) and API keys returned `401`. Andrija Djurisic (`andrija@adaptionlabs.ai`) confirmed on Dec 13 (`11:34 PM` thread): *"that is definitely not intended. We had few incidents so it is possible that your account got flagged by mistake. I have passed this to the team..."* Because account access had not yet been restored by Dec 15, final evaluation and SeatSathi proxy resilience were completed independently on Hugging Face and Kaggle `GPU T4 x2`.

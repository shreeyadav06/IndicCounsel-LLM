# IndicCounsel-LLM: Dec 17 Grand Finale Design Spec

**Date:** 2026-12-15  
**Deadline:** December 17, 2026 (HackCulture & Adaption Labs — Adaptive Intelligence Challenge)  
**Repository:** `shreeyadav06/IndicCounsel-LLM`

---

## 1. Intent & Context

Deliver a complete, reproducible, product-integrated **IndicCounsel-LLM + SeatSathi** Grand Finale submission on or before **December 17, 2026**, despite Adaption Labs account `296ae0ae-f6c4-47ff-a2f9-47eef0691180` remaining locked (`401`/`403` — *"User account is scheduled for deletion"*, escalated to `andrija@adaptionlabs.ai` on Dec 13).

Because off-platform assets are already preserved, the final 48 hours shift from cloud training to **empirical proof, Hugging Face/Kaggle cleanup, SeatSathi runtime wiring, demo packaging, and transparent organizer documentation**.

---

## 2. Preserved Assets & Identified Gaps

### Verified Off-Platform Assets
- **Working LoRA Weights:** `shreeyadav06/IndicCounsel-Gemma4-31B-LoRA` (`adapter_model.safetensors`, `adapter_config.json`, `tokenizer.json`, `trainer_state.json`, `README.md`).
- **Open Datasets (`7` JSONLs):** `shreeyadav06/IndicCounsel-Data` (including `indic_counsel_bench_250.jsonl`).
- **Local Ground-Truth Corpus:** 37 official exam PDFs (`data/raw_pdfs/`), `30,301` canonical cutoffs (`data/forge/canonical_cutoffs.json`), `100%` passing policy linter (`blueprint/policy_linter.py`), and SeatSathi frontend/proxy codebases in sibling directories (`seatsathi github upload`, `seatsathi-proxy`).
- **Audited Adaption History:** [CREDIT_LEDGER.md](../../CREDIT_LEDGER.md) (`$16,437.01` settled spend across Weeks 1–3, `53e8805f` Grade A `9.0/10`, `b09b86e4` `73.67%`, `d7264e8f` `73.96%`).

### Critical Gaps Found
1. **`shreeyadav06/IndicCounsel-Gemma4-31B-SFT` has no `.safetensors` weights** — only config files (`config.json`, `chat_template.jinja`, `generation_config.json`, `README.md`) exist because the earlier Colab tar streaming upload timed out (`ReadError: unexpected end of data`) before Adaption locked the account.
2. **Kaggle `IndicCounsel-Bench-250` proof needs updated 4-category + delta run** — initial run (`30/40 = 75.0%`) hit `10/10` on `bylaws_and_traps`, `multilingual_consistency`, and `quant_merit_prediction`, and `0/10` on `tool_calling_accuracy` prior to commit `0f4fc76` (`SEATSATHI_TOOL_SYS`), with no Base `Gemma-4-31B-it` baseline delta comparison run yet. Also `exact_cutoff_lookup` requires SeatSathi cutoff lookup (RAG) rather than blind parametric memorization.
3. **`integration/indic_counsel_worker.ts` points only to Adaption's endpoint** — needs a resilient OpenAI-compatible inference target + cutoff RAG grounding fallback so SeatSathi demos work reliably without Adaption API access.
4. **Root `README.md`, `WEEKLY_PROGRESS_CHECKLIST.md`, and Finale Dossier are still on Week 1/Week 3 drafts** — must reflect all shipped artifacts, honest benchmark results, and the Dec 17 submission packet (plus Week 3 LinkedIn & Finale posts).

---

## 3. Approaches Considered

| Approach | Summary | Trade-offs | Verdict |
|---|---|---|---|
| **Approach 1: Self-Hosted Weights + Kaggle Proof + SeatSathi Demo** | Polish HF repos (`LoRA` primary), run Base vs `LoRA` 4-category + RAG Kaggle eval, update worker + docs, record 2-min demo. | Zero dependency on Adaption unlock; guarantees complete submission by Dec 17. Doesn't include formal Adaption incident audit context for judges. | Solid baseline |
| **Approach 2: Approach 1 + Formal Organizer Audit Dossier** | Everything in Approach 1 **plus** an auditable Finale Submission Dossier documenting Week 1–3 Adaption milestones (`$16,437+`, Grade A `9.0`, `73.96%`), screenshots, and Andrija's Dec 13 accidental-flag confirmation. | Protects Weeks 1–3 leaderboard credit and explains why `SFT` full weights aren't mirrored while proving real weights + benchmarks via `IndicCounsel-Gemma4-31B-LoRA`. Low effort (`~15 min`). | **CHOSEN** |
| **Approach 3: Train Fresh Model on Kaggle/Colab** | Run new QLoRA SFT on Kaggle `T4 x2` / Colab before Dec 17. | Weekend `T4 x2` queues took 2+ hours for 40-item inference alone; high risk of missing Dec 17 polish and demo video. | **REJECTED** |

---

## 4. Goals, Non-Goals, and Anti-Goals

### Goals
1. **Honest, Reproducible Benchmark Proof (`IndicCounsel-Bench-250`):**
   - Run updated `scripts/kaggle_eval_lora.py` (`0f4fc76`) on `IndicCounsel-Gemma4-31B-LoRA` across non-RAG categories (`bylaws_and_traps`, `tool_calling_accuracy`, `quant_merit_prediction`, `multilingual_consistency`) **and** add an optional `--rag-cutoffs data/forge/canonical_cutoffs.json` grounding mode + `--base-only` toggle in `scripts/kaggle_eval_lora.py` so we can report:
     - Base `google/gemma-4-31B-it` vs `IndicCounsel-Gemma4-31B-LoRA` accuracy delta.
     - RAG-grounded accuracy on `exact_cutoff_lookup` items.
2. **Clean, Non-Misleading Hugging Face Presence:**
   - Update `shreeyadav06/IndicCounsel-Gemma4-31B-LoRA` README with verified Kaggle eval metrics, usage snippet (`use_kernels=False`, `language_model.layers` target modules), and citation.
   - Update `shreeyadav06/IndicCounsel-Gemma4-31B-SFT` README with a clear `Notice` explaining that `config/tokenizer` metadata is archived from `d7264e8f` (`73.96%`), while downloadable runnable weights are in `shreeyadav06/IndicCounsel-Gemma4-31B-LoRA` (due to Colab export cutoff prior to Dec 13 account lock). Never imply runnable `.safetensors` exist inside the `SFT` repo.
   - Verify `shreeyadav06/IndicCounsel-Data` README lists all 7 uploaded files and benchmark split accurately.
3. **Resilient SeatSathi Integration (`integration/indic_counsel_worker.ts`):**
   - Support any OpenAI-compatible inference URL (`INDIC_COUNSEL_ENDPOINT`, e.g., HF Inference / self-hosted vLLM / Kaggle-Colab Gradio-OpenAI tunnel) **plus** clean fallback handling & `KEA Choice 1–4` corrected rule enforcement (`Choice 3 = Reject & Upgrade, does NOT hold seat`, matching `SAMPLE_1` finding) inside `integration/indic_counsel_worker.ts`.
   - Ship a lightweight local SeatSathi demo verification/test script (e.g., TypeScript check / Worker unit test + sample SeatSathi RAG prompt demo script) inside `IndicCounsel-LLM` without editing the sibling `seatsathi github upload` repo destructively.
4. **Dec 17 Grand Finale Submission Packet:**
   - Update `README.md` (executive project overview, verified numbers, HF/Kaggle/GitHub links, architecture diagram/flow).
   - Create `docs/FINAL_SUBMISSION_DOSSIER.md` containing: Devpost/HackCulture project description, all verified links (HF, Kaggle, GitHub, 3 LinkedIn posts), benchmark summary tables, and Adaption Labs audit summary (`$16,437+` spend, Grade A `9.0` dataset `53e8805f`, accidental Dec 13 flag timeline).
   - Create a concrete 2-minute video recording shot list + demo script using SeatSathi's existing visuals (`SeatSathi_Landing_Page.png`, `SeatSathi_Voice_Agent.png`, `SeatSathi_System_Flow_Visual.jpg`) and terminal/Kaggle eval outputs.
   - Update `WEEKLY_PROGRESS_CHECKLIST.md` only after explicit user approval (per `AGENTS.md`).

### Non-Goals
- Recovering or programmatically scraping Adaption Labs (`401`/`403` endpoints).
- Re-training a 31B model from scratch on free Colab/Kaggle GPUs before Dec 17.
- Deploying paid cloud GPU clusters for 24/7 production hosting (`demo/Kaggle tunnel + SeatSathi client-side/Cloudflare Worker proxy` suffices for judging).

### Anti-Goals
- Leaving an empty/broken `IndicCounsel-Gemma4-31B-SFT` card that wastes a judge's `from_pretrained()` call.
- Claiming `90%+` before re-running Kaggle `0f4fc76` and observing exact logs.
- Committing secrets (`.env`, `HF_TOKEN`, API keys) or mentioning referral credit counts in public git history (`AGENTS.md` constraint).

---

## 5. Technical Decisions Made in Spec (For Builder Review)

1. **`kaggle_eval_lora.py` Strict Parity & Upgrades:**
   - Replace loose `quick_score()` checks with strict parity to `scripts/eval_indic_bench.py`'s `score_item()` (`<tool_call>` JSON parsing + `expected_tool` + `expected_args_subset`, `bylaws_and_traps` refusal check, `quant_merit_prediction` `expected_merit` + `expected_est_rank`, and `multilingual_consistency` `target_script_regex` + `required_legal_terms`).
   - Add `--base-only` CLI flag so `google/gemma-4-31B-it` runs the exact same items and system prompt (`Choice 3 = Reject & Upgrade`, exact `5` tool signatures) for an apples-to-apples Base vs `IndicCounsel-Gemma4-31B-LoRA` delta.
   - Add optional `--rag-cutoffs` flag pointing to `data/forge/canonical_cutoffs.json` to evaluate SeatSathi RAG-grounded `exact_cutoff_lookup` items cleanly without claiming parametric memorization.
2. **SeatSathi Worker (`integration/indic_counsel_worker.ts`) Upgrades:**
   - Keep `canonical_cutoffs.json` (~9 MB) **client-side** inside SeatSathi (`services/toolService.ts` & `dbQuery.ts`, already built) rather than bundling into the 1 MB Cloudflare Worker. Worker optionally accepts grounded `rag_context` in request payload.
   - Add optional secondary OpenAI-compatible fallback (`INDIC_COUNSEL_FALLBACK_ENDPOINT` + `INDIC_COUNSEL_FALLBACK_API_KEY` + `INDIC_COUNSEL_FALLBACK_MODEL`) when primary `INDIC_COUNSEL_ENDPOINT` fails or returns `401`/`403`/`5xx`, plus structured JSON error envelopes (`502`/`500`) that never leak secrets.
   - Fix `SEATSATHI_SYSTEM_PROMPT` (`Choice 3 = Reject & Upgrade; does NOT hold seat`), add request body validation, and add automated Node test (`tests/test_worker.mjs` or Python regex/AST + `tsc`/Node runtime test covering CORS, Choice 3 guard, fallback routing, and error envelopes).
3. **Hugging Face Model Cards (`scripts/publish_hf_and_kaggle.py` & live HF):**
   - Push the non-misleading `IndicCounsel-Gemma4-31B-SFT` Notice README + updated `IndicCounsel-Gemma4-31B-LoRA` preliminary card immediately in Phase 1 (so no reviewer hits an empty `SFT` repo today), then refresh all metric tables once Kaggle Run A / Run B logs are produced.
4. **Submission Dossier & Repo Docs (`README.md`, `docs/FINAL_SUBMISSION_DOSSIER.md`):**
   - Populate all verified Adaption ledger numbers (`$16,437.01`, `53e8805f` Grade A `9.0`, `73.96%`), HF links (`IndicCounsel-Gemma4-31B-LoRA`, `IndicCounsel-Data`), Kaggle eval link (`https://www.kaggle.com/code/shreehehe/indiccounsel-bench-250-gemma4-31b-lora-eval`), and Andrija's Dec 13 email summary. Use explicit `[PASTE_LINKEDIN_URL]` / `[PASTE_VIDEO_URL]` slots for any external links the user publishes on Dec 16.
   - Include a 2-minute demo script using existing SeatSathi visuals (`SeatSathi_Landing_Page.png`, `SeatSathi_Voice_Agent.png`, `SeatSathi_System_Flow_Visual.jpg`) plus live SeatSathi (`seat-sathi.vercel.app`) + Kaggle eval proof.

---

## 6. Left to Builder / Implementation Plan (`writing-plans`)
- Exact file-by-file edits and tests for `scripts/kaggle_eval_lora.py` (`--base-only`, `--rag-cutoffs`, strict `eval_indic_bench.py`-matching `quick_score`) and `tests/`.
- Exact worker hardening in `integration/indic_counsel_worker.ts` + automated verification test.
- Immediate Phase-1 `HfApi` README sync (`SFT` notice + honest `LoRA` card) and post-eval refresh command.
- Authoring `README.md` finale refresh, `docs/FINAL_SUBMISSION_DOSSIER.md` (with `[PASTE_*_URL]` slots if external links aren't posted yet), and 2-min demo shot list.
- Generating final copy-paste Kaggle notebook cells (Run A: Strict `LoRA` `SEATSATHI_TOOL_SYS`; Run B: `Base` vs `LoRA` comparison).

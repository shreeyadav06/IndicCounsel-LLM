# Week 3 & Grand Finale Execution Playbook (`IndicCounsel-LLM` / SeatSathi)

> **Master Plan Artifact:** [grand_victory_master_plan.md](file:///C:/Users/shree/.gemini/antigravity/brain/0d486838-b817-437e-bbe3-da94919a0f9c/grand_victory_master_plan.md)  
> **UI Click Guide:** [AI_Brain/adaption_ui_workflow.md](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/AI_Brain/adaption_ui_workflow.md)  
> **Live Balance & Spend Ledger:** [CREDIT_LEDGER.md](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/CREDIT_LEDGER.md)

---

## 1. Current Verified Snapshot (`Dec 05, 2026 — 14:56 IST`)

- **Week 2 Status:** Closes today **Saturday Dec 05 at 6:00 PM IST** (`~12,132` launched, `$9,954.00` settled meter @ `13:01 IST`, **`1,618` balance remaining**).
- **Live Active Job:** `v3_indic_counsel_sft_1500.jsonl` running `Improve Data Quality` (`15 Credits`, `~29 min` est., expected completion `~3:25 PM IST`).
- **Week 3 Window:** Opens **today Dec 05 after 6:00 PM IST -> Dec 12**.
- **Grand Finale Window:** **Dec 10 -> Dec 17** (`₹1,50,000` 1st / `₹1,00,000` 2nd / `₹50,000` 3rd).

---

## 2. Verified Artifacts Built & Tested (`100.0%` Pass)

| Artifact | Path | Verified Metrics | Git Status |
|---|---|---|---|
| **Cleaned Multilingual Corpus** | `data/release/seatsathi_kcet_clean_multilingual.jsonl` via [scripts/extract_seatsathi_corpus.py](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/scripts/extract_seatsathi_corpus.py) | `26,346` clean rows (`232.7` avg words; `en: 23,182`, `deva_hi_mr: 913`, `ta: 459`, `bn: 457`, `kn: 451`, `ml: 443`, `te: 441`); `0` off-topic leaks; `100.0%` Blueprint | Gitignored (`data/release/`, HF/Kaggle upload) |
| **`v3` SFT Seed** | [data/forge/v3_indic_counsel_sft_1500.jsonl](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/data/forge/v3_indic_counsel_sft_1500.jsonl) via [scripts/build_v3_elite_and_dpo.py](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/scripts/build_v3_elite_and_dpo.py) | `1,500` unique rows (`2.53 MB`, `9` Indian languages, `187.0` avg words, `min 98w`, `100.0%` Blueprint) | Tracked on GitHub |
| **`v3` DPO Alignment Pairs** | `data/forge/v3_dpo_12k_seat_sathi.jsonl` via [scripts/build_v3_elite_and_dpo.py](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/scripts/build_v3_elite_and_dpo.py) | `12,000` unique pairs (`16.13 MB`, `115.3` avg chosen words, `100.0%` chosen Blueprint pass, `4,800` rejected policy traps caught) | Gitignored (`*dpo_12k*.jsonl`, Adaption/HF upload) |
| **`IndicCounsel-Bench-250`** | [benchmarks/indic_counsel_bench_250.jsonl](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/benchmarks/indic_counsel_bench_250.jsonl) + [scripts/eval_indic_bench.py](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/scripts/eval_indic_bench.py) | `250` held-out items (`80` exact cutoffs, `50` bylaws/traps, `50` SeatSathi tools, `40` quant math, `30` 9-lang voice); `0` train overlap; `250/250 (100.0%)` oracle pass | Tracked on GitHub |
| **Test Suite** | [tests/test_v3_and_bench.py](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/tests/test_v3_and_bench.py), [tests/test_v2_seeds.py](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/tests/test_v2_seeds.py), [tests/test_blueprint_audit.py](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/tests/test_blueprint_audit.py) | `v3` + Bench + Clean Corpus PASS; `v2` (`2,000/2,000`) PASS; Blueprint Audit (`11,000/11,000`) PASS | Tracked on GitHub |

---

## 3. Exact Week 3 Run Sequence (Anti-Hallucination & Credit Discipline)

### Run 1 — `Improve Data Quality` on `v3_indic_counsel_sft_1500.jsonl` (`IN PROGRESS`)
- **Settings:** `Instruction dataset` -> `No` expansion -> `Yes` brand guidelines -> `Prompt Deduplication` + `House Special` + `Prompt Rephrase` + `Reasoning traces` + `Hallucination mitigation` -> Length: `Extensive` + SeatSathi Blueprint.
- **Cost:** `15 Credits` (`~29 min`).

### Run 2 — `AutoScientist` SFT on Enhanced `v3` (`Launch After 6:00 PM IST`)
- **Dataset:** Select finished `Enhanced` output from Run 1 (**NEVER** raw `Original` only).
- **Ratio Guardrail:** Set **Same Domain (`Academic & Education`) = `12,000–15,000`** and **Other Domains = `10,000–12,000`** (`~25K–29K` total matching `#1–#3` sweet spot). **DO NOT** run `40K + 50K` raw diversity floods.
- **Compute Spend:** Pick `Gemma 4 31B Instruct` or `Qwen/Qwen3.6-27B`, **`Full SFT`**, **`8x H100`**, `max_iterations >= 3`.

### Run 3 — `Preference pairs` + `AutoScientist` DPO Alignment (`Launch Parallel Prep Now / Train Week 3`)
- **Upload:** `data/forge/v3_dpo_12k_seat_sathi.jsonl` (`12,000` pairs — meets `docs.adaptionlabs.ai` minimum `12,000` DPO requirement).
- **Flow:** `Improve Data Quality` -> `Preference pairs` -> `No` expansion -> `Yes` global constraints -> `AutoScientist` (`Training Method: Alignment / DPO`, `8x H100`) to flip leaderboard **`Alignment: Yes`**.

### Run 4 — Multilingual Localization Burn for SeatSathi & Hugging Face (`Week 3`)
- **Upload/Clone:** `v3_indic_counsel_sft_1500.jsonl` -> `Expand` (**Same Task ONLY**, `0` General Diversity) + `Localize` across `hi, kn, ta, te, mr, bn, ml, gu`.

### Run 5 — Grand Finale Packaging (`Dec 10–17`)
1. Run `python scripts/eval_indic_bench.py --predictions <model_preds.jsonl>` comparing base vs fine-tuned `IndicCounsel-LLM` (`SFT` + `DPO`).
2. Publish open-weights models + `seatsathi_kcet_clean_multilingual.jsonl` + `v3_indic_counsel_sft_1500.jsonl` + `v3_dpo_12k_seat_sathi.jsonl` + `IndicCounsel-Bench-250` on **Hugging Face & Kaggle**.
3. Wire inference + `toolsDeclaration` (`find_matching_colleges`, `get_college_recommendations`, `get_specific_college_cutoff`, `get_college_info`, `extract_pdf_data`) into **SeatSathi**.

---

## 4. Turnkey Week 3 Automation & Release Assets
- **9-Language Track B Voice/OCR Seed (`3,000` rows, `4.99 MB`):** [data/forge/v3_voice_9lang_3000.jsonl](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/data/forge/v3_voice_9lang_3000.jsonl) via [scripts/build_v3_multilingual_scale.py](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/scripts/build_v3_multilingual_scale.py) — ready for `Expand` (`Same Task` + `Same Domain` only, `0` General Diversity) + `Localize` across `kn, hi, ta, te, mr, bn, ml, gu`.
- **Official Adaption SDK CLI (`--estimate` / `--execute`):** [scripts/run_adaption_sdk.py](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/scripts/run_adaption_sdk.py) enforces `12K Same + 10K Other`, `Full SFT`, `Alignment (DPO)`, and `general_rows=0` localization guardrails via `ADAPTION_API_KEY`.
- **Live Endpoint Benchmark Scorer:** [scripts/eval_indic_bench.py](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/scripts/eval_indic_bench.py) now supports `--endpoint <url> --model <id> --save-preds <path>` on all `250` items.
- **Hugging Face & Kaggle Cards:** [docs/MODEL_AND_DATASET_CARDS.md](file:///c:/Users/shree/OneDrive/Desktop/New%20folder%20%282%29/Adaptive%20Intelligence%20Challenge/docs/MODEL_AND_DATASET_CARDS.md) ready for `shreeyadav06/indic-counsel-llm` and `shreeyadav06/indic-counsel-data`.

---

## 5. Model Weight & Dataset Publishing Note (Direct Cloud-to-HF/Kaggle)
- **Fastest Path — Direct UI Push (`0` Local Download):**
  - **Models (`105.7 GB` weights + tokenizer + config):** Open the dataset -> **`AutoScientist`** tab -> **Hugging Face (`Add key` with Write token)** and **Kaggle (`Connect`)** to push full trained weights cloud-to-cloud, unlocking `WarmStart` DPO on top of `d7264e8f` (`74.0%`).
  - **Datasets (`23,376+` rows):** Open the dataset -> **`Share`** tab (or SDK `datasets.publish(dataset_id, target="huggingface"|"kaggle")`) -> **Hugging Face / Kaggle**.
- **Fallback (CLI Streaming, `~5 GB` peak disk):** If exporting manually, stream `tarfile.open(..., mode="r|gz")` one shard at a time via `scripts/publish_hf_and_kaggle.py` so local `C:` (`68.3 GB` free) never fills up.

---

## 6. Pending Hugging Face Export Queue (Active / Completed Cloud Runs)
Publish these directly from Adaption (`Share -> Hugging Face -> Export` for datasets, or `publish_hf_and_kaggle.py` for LoRA weights) once running jobs finish:
1. **`fd0aef5b-c292-434f-b5a9-cd24fa8aa59d`** (`indic_counsel_invent_5000`, `5,000` rows, `score 8.4`, `succeeded`) -> Export to `shreeyadav06/IndicCounsel-Data` (`Share` tab).
2. **`0dfff4fc-8d3d-4eb3-bce2-b57c7efb8bea`** (`indic_counsel_invent_testing_5000`, `5,000` rows, `score 8.4`, `succeeded`) -> Export via `Share` tab.
3. **`18a8a27a-960a-4f6f-90bb-8bc86876b26d`** (`indic_counsel_apex_combined_13k`, `13,000` rows, `succeeded`) -> Export & AutoScientist (`bca95526`, `48K` eff., `5` iters).
4. **`ab1db46c-ccbb-4990-ab21-533cff66211a`** (`v5_apex_1500_for_dpo`, `12.5K` native `preference_pairs`, `running`) -> Launch 2-stage SFT->DPO `alignment` once finished, then export.
5. **`2ab300b6-4e18-4473-a37f-a00cba9035c0`** (`indic_counsel_invent_stem_5000`, `5,000` STEM rows, `running`) -> Export once `succeeded`.
6. **`b09b86e4-3917-4cc5-8203-53816624a8b9`** (`v5_apex_1500_sft` `Full SFT`, `20K+15K`, `5` iters, `65.09%` `it=1/5`) -> Track final score & export when unlocked.

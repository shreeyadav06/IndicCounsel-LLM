# Dec 16 Tomorrow Action List (1 Day Before Dec 17 11:59 PM Deadline)

## 1. Kaggle Evaluation (`Morning`)
- [ ] Check `Version #6` logs (`IndicCounsel-Bench-250-Gemma4-31B-LoRA-Eval`) -> copy JSON `accuracy_pct` & `by_category`.
- [ ] Queue **Run B** (`--base-only --limit 20` vs `--limit 20`) and **Run C** (`--include-rag --category exact_cutoff_lookup --rag-cutoffs data/forge/rag_cutoffs_kcet_comedk.json --limit 20`) from `docs/KAGGLE_FINALE_CELLS.md`.
- [ ] Update `docs/FINAL_SUBMISSION_DOSSIER.md` + `docs/MODEL_AND_DATASET_CARDS.md`, then run `python scripts/publish_hf_and_kaggle.py --sync-all-cards`.

## 2. Boost Kaggle Dataset Usability (`6.25 -> 10.00`)
On `https://www.kaggle.com/datasets/shreehehe/indiccounsel-data-and-indiccounsel-bench-250`:
- [ ] **Upload an image:** Upload `SeatSathi_Landing_Page.png` or `SeatSathi_System_Flow_Visual.jpg` from `seatsathi github upload`.
- [ ] **Add file information:** Add 1-line descriptions for the 7 `.jsonl` files (`v3_indic_counsel_sft_1500.jsonl`, `v5_apex_1500_sft.jsonl`, `v3_dpo_12k_seat_sathi.jsonl`, `v3_voice_9lang_3000.jsonl`, `v3_reasoning_sft_2500.jsonl`, `seatsathi_kcet_clean_multilingual.jsonl`, `indic_counsel_bench_250.jsonl`).
- [ ] **Specify provenance:** `Synthesized and curated from 37 official KCET/KEA, COMEDK, JEE JoSAA, and NEET MCC bulletins via Forge & Adaption Adaptive Data.`
- [ ] **Specify update frequency:** Set to `Never` or `Quarterly` (`Metadata` / `Data Card`).
- [ ] **Publish a notebook:** Click **+ Add Input** inside `IndicCounsel-Bench-250-Gemma4-31B-LoRA-Eval` and attach `IndicCounsel-Data & IndicCounsel-Bench-250` (links Notebook + Dataset -> `10.0` usability!).

## 3. Organizers, Demo & Final Submit (`Afternoon / Evening`)
- [ ] Check Gmail for `support@hackculture.in` / `andrija@adaptionlabs.ai` reply; join **AMA Session 2 at 6:00 PM IST (Dec 16)** if account `296ae0ae` is still locked.
- [ ] Record 2-min walkthrough using `docs/DEMO_SCRIPT_2MIN.md` and upload to YouTube/Loom.
- [ ] Paste video + Week 2/3 LinkedIn URLs into `docs/FINAL_SUBMISSION_DOSSIER.md`, approve `WEEKLY_PROGRESS_CHECKLIST.md`, and submit on HackCulture before **Dec 17, 11:59 PM**.

---
license: apache-2.0
language:
- en
- hi
- kn
- ta
- te
- mr
- bn
- ml
tags:
- indic-counsel
- seatsathi
- college-admissions
- kcet
- comedk
- jee-josaa
- neet-ug
- adaption-labs
- gemma-4
---

# IndicCounsel-LLM & IndicCounsel-Data

**Author:** Shree Yadav ([`@shreeyadav06`](https://huggingface.co/shreeyadav06))  
**Live Application:** [SeatSathi (`seat-sathi.vercel.app`)](https://seat-sathi.vercel.app/)  
**Source Repository:** [github.com/shreeyadav06/IndicCounsel-LLM](https://github.com/shreeyadav06/IndicCounsel-LLM)  
**Built With:** Adaption Labs AutoScientist & Adaptive Data (`HackCulture x Adaption Labs Adaptive Intelligence Challenge`)

---

## 1. Hugging Face Model Cards

### `shreeyadav06/IndicCounsel-Gemma4-31B-LoRA` (Primary Runnable Weights — Complete `adapter_model.safetensors`)
- **Base Model:** `google/gemma-4-31B-it` (`PEFT / LoRA`, `r=16, alpha=32`, `all-linear`, `n_epochs=2.0`)
- **Training Dataset:** `v5_apex_1500_sft.jsonl` (`1,500` curated Blueprint-verified rows + `15K` domain + `12K` general AutoScientist augmentation)
- **Adaption AutoScientist Result:** **`71.04%` win rate (`5/5` iterations)** | **`+87%` completion quality gain** during `datasets.adapt`
- **Remapped Layer Compatibility:** Tensor keys mapped to `model.language_model.layers.*` for full `google/gemma-4-31B-it` VLM/text compatibility.

### `shreeyadav06/IndicCounsel-Gemma4-31B-SFT` (Config/Tokenizer Metadata Archive — `73.96%` SFT)
- **Base Model:** `google/gemma-4-31B-it` (`Full SFT`, `n_epochs=2.0`, `lr=3e-6`, `batch_size=8`)
- **Training Dataset:** `v3_indic_counsel_sft_1500.jsonl` (`1,500` rows + `12K` domain + `10K` general)
- **Adaption AutoScientist Result:** **`73.96%` win rate (`4/4` iterations)**
- **Hosting Note:** Contains config/tokenizer metadata only (full `.safetensors` archive upload timed out prior to Dec 13 account lock); use [`shreeyadav06/IndicCounsel-Gemma4-31B-LoRA`](https://huggingface.co/shreeyadav06/IndicCounsel-Gemma4-31B-LoRA) for runnable inference.

### Capabilities & Blueprint Enforcement
1. **Zero-Hallucination Cutoff Policy:** Cites verified official Year/Round closing ranks from 37 government/exam PDFs + `collegeData.json` (`267` KCET colleges) / `comedkData.json` (`161` COMEDK colleges), or explicitly refuses + emits structured `<tool_call>` JSON matching SeatSathi's `toolsDeclaration`.
2. **Strict Reservation & Bylaw Segregation:** Enforces exact boundaries across `GM`, `2AG`, `2AK`, `2AR`, `3BG`, `SCG`, `STG`, `SNQ`, `KKR/HKR (Article 371J)`, KEA `Choice 1–4`, JoSAA `Float/Slide/Freeze`, and MCC Round 3 state-quota debarment.
3. **9-Language Voice & Text Fidelity:** English, Hinglish, Hindi, Kannada, Tamil, Telugu, Marathi, Bengali, and Malayalam while retaining official KEA legal terms verbatim.

### Evaluation Protocol (`IndicCounsel-Bench-250`)
- **Base `google/gemma-4-31B-it` (`exact_cutoff_lookup` offline, 25 items):** **`0/25 (0.0%)`** without RAG lookup (`missing_cutoff`, `missing_band`, `missing_year_or_round`).
- **Preliminary Kaggle `GPU T4 x2` Non-RAG 4-bit Run (`IndicCounsel-Gemma4-31B-LoRA`, 40 balanced items, `version #3`):** **`30/40 (75.0%)`** overall — **`10/10` `bylaws_and_traps`**, **`10/10` `multilingual_consistency`**, **`10/10` `quant_merit_prediction`**, `0/10` `tool_calling_accuracy` (recorded before adding `SEATSATHI_TOOL_SYS` schema prompt in `scripts/kaggle_eval_lora.py`).
- **4-bit LoRA Loading Note (Kaggle `T4 x2`):** Pass `use_kernels=False` when loading `google/gemma-4-31B-it` and scope `PeftConfig.target_modules` to `language_model.layers` projections (`q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`).
- Evaluate Base vs LoRA or RAG cutoffs directly:
```bash
python scripts/kaggle_eval_lora.py --limit 40 --out /kaggle/working/lora_strict_40.jsonl
python scripts/kaggle_eval_lora.py --base-only --limit 20 --out /kaggle/working/base_strict_20.jsonl
python scripts/eval_indic_bench.py --endpoint https://YOUR_ENDPOINT/v1 --model shreeyadav06/IndicCounsel-Gemma4-31B-LoRA --save-preds bench_preds.jsonl
```

---

## 2. Hugging Face & Kaggle Dataset Card (`shreeyadav06/IndicCounsel-Data`)

| Split / File | Records | Purpose | License |
|---|---|---|---|
| `v3_indic_counsel_sft_1500.jsonl` | `1,500` unique rows | Compact reasoning + Blueprint SFT seed (`9` Indian languages, `73.96%` SFT) | Apache 2.0 |
| `v5_apex_1500_sft.jsonl` | `1,500` unique rows | Natural-prompt Grade-A SFT seed (`236.5` avg words, `+87%` completion gain, `71.04%` LoRA) | Apache 2.0 |
| `v3_dpo_12k_seat_sathi.jsonl` | `12,000` preference pairs | Contrastive `prompt / chosen / rejected` DPO alignment (`8.2/10` Adaption score, `+17.1%` gain, `4,800` caught traps) | Apache 2.0 |
| `v3_voice_9lang_3000.jsonl` | `3,000` unique rows | Low-latency 9-language Voice, Scorecard OCR & Tool Calling seed | Apache 2.0 |
| `v3_reasoning_sft_2500.jsonl` | `2,500` unique rows | Explicit `reasoning_trace` step-by-step arithmetic & bylaw verification | Apache 2.0 |
| `seatsathi_kcet_clean_multilingual.jsonl` | `26,346` cleaned rows | Extracted pure counseling & Indic-localized corpus (`0` off-topic leakage, `232.7` avg words) | Apache 2.0 |
| `indic_counsel_bench_250.jsonl` | `250` held-out items | Zero-overlap benchmark (`exact_cutoff_lookup`, `bylaws_and_traps`, `tool_calling_accuracy`, `quant_merit_prediction`, `multilingual_consistency`) | Apache 2.0 |

---

## 3. Kaggle T4 Benchmark Snippet
```python
!git clone https://github.com/shreeyadav06/IndicCounsel-LLM.git
%cd IndicCounsel-LLM
!python tests/test_v3_and_bench.py
!python scripts/eval_indic_bench.py --verify-ground-truth
```

# IndicCounsel-LLM: Sovereign Multilingual & Agentic Admission Intelligence

Submission for the **Adaptive Intelligence Challenge** (Adaption Labs & HackCulture) | **Core AI Engine for [SeatSathi](https://seat-sathi.vercel.app/)**.

[![Hugging Face LoRA](https://img.shields.io/badge/%F0%9F%A4%97%20Weights-IndicCounsel--Gemma4--31B--LoRA-yellow)](https://huggingface.co/shreeyadav06/IndicCounsel-Gemma4-31B-LoRA)
[![Hugging Face Dataset](https://img.shields.io/badge/%F0%9F%A4%97%20Datasets-IndicCounsel--Data-blue)](https://huggingface.co/datasets/shreeyadav06/IndicCounsel-Data)
[![Kaggle Dataset](https://img.shields.io/badge/Kaggle-IndicCounsel--Data-20BEFF)](https://www.kaggle.com/datasets/shreehehe/indiccounsel-data-and-indiccounsel-bench-250)
[![Demo Video](https://img.shields.io/badge/Demo%20Video-Watch%20Walkthrough-red)](https://drive.google.com/file/d/1IwVsdt2LGoc_VpBAjCT57QtIeJmUKmC-/view?usp=sharing)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-green.svg)](LICENSE)

---

## Overview

`IndicCounsel-LLM` is a domain-adapted `google/gemma-4-31B-it` counseling system built for Indian college admissions (**KCET/KEA, COMEDK UGET, JEE JoSAA/CSAB, and NEET UG/MCC**). It powers **SeatSathi** ([Live App](https://seat-sathi.vercel.app/) | [Frontend Repo](https://github.com/shreeyadav06/seatsathi) | [Demo Walkthrough Video](https://drive.google.com/file/d/1IwVsdt2LGoc_VpBAjCT57QtIeJmUKmC-/view?usp=sharing)) with strict bylaw guardrails, 9-language responses, quantitative rank prediction, and `<tool_call>` retrieval over verified government cutoff tables.

---

## Key Verified Results

| Milestone / Metric | Verified Result | Reference |
|---|---|---|
| **Official Cutoff Corpus** | **37 PDFs -> 30,301 verified cutoffs** | `scripts/forge_pipeline.py` -> `data/forge/canonical_cutoffs.json` |
| **Blueprint Zero-Hallucination Audit** | **`100.0%` (`11,000 / 11,000`)** | `tests/test_blueprint_audit.py` |
| **IndicCounsel-Bench-250 Oracle** | **`100.0%` (`250 / 250`, `0` train overlap)** | `tests/test_v3_and_bench.py` |
| **Adaption Quality Upgrade (`53e8805f`)** | **Grade A (`9.0 / 10`, `33%` percentile)** | `reasoning_traces` + `prompt_rephrase` + `deduplication` + Blueprint |
| **Best AutoScientist Runs (`Gemma 4 31B`)** | **`73.96%` SFT** (`d7264e8f`) / **`73.67%`** (`b09b86e4`) / **`71.04%` LoRA** (`aa57627d`) | Adaption AutoScientist co-optimization |
| **Kaggle `GPU T4 x2` 4-bit LoRA Eval (`version #3`)** | **`30 / 40` (`75.0%`) preliminary** (`10/10` bylaws, `10/10` multilingual, `10/10` quant math) | Updated strict tool/RAG/delta runner in [scripts/kaggle_eval_lora.py](scripts/kaggle_eval_lora.py) |

> **Hugging Face Weights Note:** Complete runnable PEFT/LoRA weights (`adapter_model.safetensors`, `71.04%` AutoScientist) live at [`shreeyadav06/IndicCounsel-Gemma4-31B-LoRA`](https://huggingface.co/shreeyadav06/IndicCounsel-Gemma4-31B-LoRA). [`shreeyadav06/IndicCounsel-Gemma4-31B-SFT`](https://huggingface.co/shreeyadav06/IndicCounsel-Gemma4-31B-SFT) is a config/tokenizer metadata archive for `d7264e8f` (`73.96%`) and links directly to the runnable LoRA adapter.

---

## Repository Structure

```text
.
├── benchmarks/             # IndicCounsel-Bench-250 (250 held-out items) + generator
├── blueprint/              # Policy JSON rules and automated compliance linter
├── data/
│   ├── extracted/          # Pre-parsed coordinate text dumps and JSON cutoffs
│   ├── forge/              # 30,301 canonical cutoffs, SFT seeds (v2–v5), and policies
│   ├── raw_pdfs/           # 37 official PDFs for KCET, COMEDK, JEE/JoSAA, and NEET
│   └── release/            # Cleaned multilingual corpus & Kaggle dataset bundle
├── docs/                   # Design specs, execution plans, Finale Dossier, HF/Kaggle cards, Demo script
├── integration/            # SeatSathi Cloudflare Worker proxy with primary-to-fallback routing
├── scripts/                # PDF extractors, Forge/Expand builders, Kaggle 4-bit eval, HF publisher
├── tests/                  # Python dataset/bench/eval tests + Node Worker unit tests
├── video/                  # HyperFrames Studio compositions, Kokoro-82M VO & capture scripts
└── CREDIT_LEDGER.md        # Chronological Adaption Labs compute & run audit log
```

---

## Quickstart & Verification

### 1. Run Local Validation Suites
```powershell
python tests/test_blueprint_audit.py
python tests/test_v2_seeds.py
python tests/test_v3_and_bench.py
python tests/test_kaggle_eval.py
node --test tests/test_worker.mjs
```

### 2. Run 4-Bit LoRA vs Base Evaluation on Kaggle (`GPU T4 x2`)
See full copy-paste commands in [docs/KAGGLE_FINALE_CELLS.md](docs/KAGGLE_FINALE_CELLS.md):
```bash
python scripts/kaggle_eval_lora.py --limit 40 --out /kaggle/working/lora_strict_40.jsonl
python scripts/kaggle_eval_lora.py --base-only --limit 20 --out /kaggle/working/base_strict_20.jsonl
python scripts/kaggle_eval_lora.py --include-rag --category exact_cutoff_lookup --rag-cutoffs data/forge/rag_cutoffs_kcet_comedk.json --limit 20 --out /kaggle/working/lora_rag_20.jsonl
```

### 3. Submission Dossier & Demo Walkthrough
- **Submission Copy-Paste Packet:** [docs/FINAL_SUBMISSION_DOSSIER.md](docs/FINAL_SUBMISSION_DOSSIER.md)
- **2-Minute Video Script:** [docs/DEMO_SCRIPT_2MIN.md](docs/DEMO_SCRIPT_2MIN.md)
- **HF / Kaggle Cards:** [docs/MODEL_AND_DATASET_CARDS.md](docs/MODEL_AND_DATASET_CARDS.md)

## License
Licensed under the [Apache License 2.0](LICENSE).

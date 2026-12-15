---
license: apache-2.0
base_model: google/gemma-4-31B-it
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
- gemma-4
- archival-metadata
---

# IndicCounsel-Gemma4-31B-SFT (Metadata Archive Notice)

> **IMPORTANT FOR REVIEWERS & USERS:**  
> This repository contains **config/tokenizer metadata only** from AutoScientist run `d7264e8f-99f2-4b6c-a3ac-d467e488cce2` (`73.96%` AutoScientist win rate on `v3_indic_counsel_sft_1500.jsonl`). Full `.safetensors` weight shards are **not hosted** in this repository because streaming the `~62 GB` full-parameter archive via Colab timed out (`ReadError`) prior to an accidental Adaption account lock on December 13, 2026.  
>  
> **Use our runnable weights here:** [`shreeyadav06/IndicCounsel-Gemma4-31B-LoRA`](https://huggingface.co/shreeyadav06/IndicCounsel-Gemma4-31B-LoRA) (complete `adapter_model.safetensors`, verified in 4-bit on Kaggle `GPU T4 x2`).  
> **Download datasets & benchmark here:** [`shreeyadav06/IndicCounsel-Data`](https://huggingface.co/datasets/shreeyadav06/IndicCounsel-Data).

---

## Verified Training Record (`d7264e8f`)

- **Base Model:** `google/gemma-4-31B-it` (`Full SFT`, `n_epochs=2.0`, `lr=3e-6`, `batch_size=8`)
- **Dataset:** `v3_indic_counsel_sft_1500.jsonl` (`1,500` Blueprint-verified rows + `12K` domain + `10K` general AutoScientist augmentation)
- **Adaption AutoScientist Result:** **`73.96%` win rate (`4/4` iterations)**
- **Source & Reproduction Repo:** [`shreeyadav06/IndicCounsel-LLM`](https://github.com/shreeyadav06/IndicCounsel-LLM)

---

## Run the Published Adapter Instead (`4-bit Kaggle T4 x2`)

```bash
git clone https://github.com/shreeyadav06/IndicCounsel-LLM.git
cd IndicCounsel-LLM
python scripts/kaggle_eval_lora.py --limit 40 --out lora_eval.jsonl
```

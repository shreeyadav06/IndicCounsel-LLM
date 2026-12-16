# Turnkey Kaggle `GPU T4 x2` Finale Evaluation Playbook

> Clones `shreeyadav06/IndicCounsel-LLM` cleanly inside Kaggle so evaluation stays 100% synced with `scripts/kaggle_eval_lora.py` and `data/forge/canonical_cutoffs.json`.  
> **Settings on Kaggle:** Accelerator = **`GPU T4 x2`**, Internet = **`ON`**, Persistence = **`No persistence`**.

---

## Cell 1 — Clean Disk, Install `bitsandbytes`, Clone Repo

Run this once at the top of the Kaggle notebook (keeps disk safely under `57.6 GiB`):

```python
!rm -rf /root/.cache/pip /tmp/* /kaggle/working/IndicCounsel-LLM
!df -h /

import sys, subprocess
subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "-U", "bitsandbytes>=0.46.1"])

!git clone -q https://github.com/shreeyadav06/IndicCounsel-LLM.git /kaggle/working/IndicCounsel-LLM
%cd /kaggle/working/IndicCounsel-LLM
```

---

## Run A — Primary Proof (`IndicCounsel-Gemma4-31B-LoRA`, 40 Balanced Non-RAG Items, ~90 min)

Evaluates 10 items each of `bylaws_and_traps`, `tool_calling_accuracy`, `quant_merit_prediction`, and `multilingual_consistency` using strict `eval_indic_bench.py`-matching checks and `SEATSATHI_TOOL_SYS`:

```python
!python scripts/kaggle_eval_lora.py --limit 40 --out /kaggle/working/lora_strict_40.jsonl
```

---

## Run B — Base Baseline Delta (`google/gemma-4-31B-it` Without LoRA, 20 Balanced Items, ~45 min)

Runs the base model under the **exact same system prompts and strict scorer** for an apples-to-apples **Base vs LoRA** delta table:

```python
!python scripts/kaggle_eval_lora.py --base-only --limit 20 --out /kaggle/working/base_strict_20.jsonl
!python scripts/kaggle_eval_lora.py --limit 20 --out /kaggle/working/lora_strict_20.jsonl
```

---

## Run C — SeatSathi RAG & Calibration Grounded Lookup (`exact_cutoff_lookup` + `quant_merit_prediction`, ~40 min)

Injects exact-year, exact-round verified records from `data/forge/rag_cutoffs_kcet_comedk.json` (`38,151` KCET + COMEDK entries) and SeatSathi rank calibration bands (`KCET_BANDS` x1.04 + `COMEDK_BANDS`) cleanly without modifying unassisted Run A/B:

```python
!python scripts/kaggle_eval_lora.py --include-rag --category exact_cutoff_lookup --rag-cutoffs data/forge/rag_cutoffs_kcet_comedk.json --limit 20 --out /kaggle/working/lora_rag_cutoff_20.jsonl
!python scripts/kaggle_eval_lora.py --include-rag --category quant_merit_prediction --rag-cutoffs data/forge/rag_cutoffs_kcet_comedk.json --limit 10 --out /kaggle/working/lora_rag_quant_10.jsonl
```

---

## Post-Run Refresh

1. Copy the printed JSON summary (`accuracy_pct`, `by_category`) into [docs/FINAL_SUBMISSION_DOSSIER.md](FINAL_SUBMISSION_DOSSIER.md) and [docs/MODEL_AND_DATASET_CARDS.md](MODEL_AND_DATASET_CARDS.md).
2. Re-sync Hugging Face cards in one command:
   ```powershell
   python scripts/publish_hf_and_kaggle.py --sync-all-cards
   ```

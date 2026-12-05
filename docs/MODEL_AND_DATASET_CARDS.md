# Hugging Face & Kaggle Release Package (`IndicCounsel-LLM` & `IndicCounsel-Data`)

> Ready-to-publish release cards for Week 3 & Grand Finale (`Dec 10–17`). Fill `<LIVE_SCORE>` columns from `scripts/eval_indic_bench.py --endpoint ...` once Adaption endpoints deploy.

---

## 1. Hugging Face Model Card (`shreeyadav06/indic-counsel-llm`)

### Summary
`IndicCounsel-LLM` is an open-weights, zero-hallucination admission intelligence family built on Adaption Labs (`SFT -> DPO Alignment`) to power **SeatSathi** ([seat-sathi.vercel.app](https://seat-sathi.vercel.app/) | [GitHub](https://github.com/shreeyadav06/IndicCounsel-LLM)) across **KCET (KEA), COMEDK UGET, JEE (JoSAA/CSAB), and NEET UG (MCC)**.

### Capabilities & Blueprint Enforcement
1. **Zero-Hallucination Cutoff Policy:** Cites verified official Year/Round closing ranks from 37 government/exam PDFs + `collegeData.json` (`267` KCET colleges) / `comedkData.json` (`161` COMEDK colleges), or explicitly refuses + emits structured `<tool_call>` JSON matching SeatSathi's `toolsDeclaration`.
2. **Strict Reservation & Bylaw Segregation:** Enforces exact boundaries across `GM`, `2AG`, `2AK`, `2AR`, `3BG`, `SCG`, `STG`, `SNQ`, `KKR/HKR (Article 371J)`, KEA `Choice 1–4`, JoSAA `Float/Slide/Freeze`, and MCC Round 3 state-quota debarment.
3. **9-Language Voice & Text Fidelity:** English, Hinglish, Hindi, Kannada, Tamil, Telugu, Marathi, Bengali, and Malayalam while retaining official KEA legal terms verbatim.

### Evaluation Protocol (`IndicCounsel-Bench-250`)
Evaluate any checkpoint cleanly on T4/L4 or API endpoint:
```bash
python scripts/eval_indic_bench.py --endpoint https://YOUR_ENDPOINT/v1 --model shreeyadav06/indic-counsel-llm --save-preds bench_preds.jsonl
```

---

## 2. Hugging Face & Kaggle Dataset Card (`shreeyadav06/indic-counsel-data`)

| Split / File | Records | Purpose | License |
|---|---|---|---|
| `v3_indic_counsel_sft_1500.jsonl` | `1,500` unique rows | Compact reasoning + Blueprint SFT seed (`9` Indian languages) | Apache 2.0 |
| `v3_dpo_12k_seat_sathi.jsonl` | `12,000` preference pairs | Contrastive `prompt / chosen / rejected` DPO alignment (`0%` Blueprint violations on `chosen`; `4,800` caught traps in `rejected`) | Apache 2.0 |
| `v3_voice_9lang_3000.jsonl` | `3,000` unique rows | Low-latency 9-language Voice, Scorecard OCR & Tool Calling seed | Apache 2.0 |
| `seatsathi_kcet_clean_multilingual.jsonl` | `26,346` cleaned rows | Extracted pure counseling & Indic-localized corpus (`0` off-topic leakage, `232.7` avg words) | Apache 2.0 |
| `indic_counsel_bench_250.jsonl` | `250` held-out items | Zero-overlap benchmark (`exact_cutoff_lookup`, `bylaws_and_traps`, `tool_calling_accuracy`, `quant_merit_prediction`, `multilingual_consistency`) | Apache 2.0 |

---

## 3. Kaggle T4 Benchmark Snippet
```python
!git clone https://github.com/shreeyadav06/IndicCounsel-LLM.git
%cd IndicCounsel-LLM
!python tests/test_v3_and_bench.py
!python scripts/eval_indic_bench.py --verify-ground-truth
# Compare open-weights base vs fine-tuned SFT/DPO endpoint:
# !python scripts/eval_indic_bench.py --endpoint "$ENDPOINT_URL" --model "$MODEL_ID"
```

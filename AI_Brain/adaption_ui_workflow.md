# Adaption Labs UI Workflow Notes (Local Only — Gitignored)

> Stored under `AI_Brain/` (excluded via `.gitignore`). Never commit or push this file.

---

## Step-by-Step UI Screen Flow

### Screen 1: Home / Action Selection (`adaptionlabs.ai/app`)
- **Adaptive Data**
  - `Invent a Dataset`: Generate synthetic data from objective prompt + domains.
  - **`Improve Data Quality`**: Convert existing uploaded dataset into high-quality `Enhanced` training rows (`Instruction dataset` or `Preference pairs`). **Always run this BEFORE AutoScientist.**
  - `Expand Your Dataset`: Grow dataset with similar data, translations, or localization.
- **Adaptive Intelligence**
  - `Train with AutoScientist`: Train SFT or DPO Alignment model on an Adapted dataset.
  - `Deploy a Self-Improving Model`: Deploy endpoints.

---

### Screen 2: Inside `Improve Data Quality` -> Training Dataset Type
After uploading JSONL, Adaption asks: *"What type of training dataset do you want to build?"*
1. **`Instruction dataset` (Left Card):** Use for supervised fine-tuning (`SFT`) datasets such as `data/forge/v3_indic_counsel_sft_1500.jsonl` (`prompt = instruction`, `completion = response`).
2. **`Preference pairs` (Right Card):** Use for DPO alignment datasets such as `data/forge/v3_dpo_12k_seat_sathi.jsonl` (`prompt`, `chosen`, `rejected`).

---

### Week 3 Recommended Parameter Discipline
- **Do NOT** run `40K Same + 50K Diversity` (`90K`) on top of raw `Expand` (`55K`), which dilutes `Domain Win %`.
- **SFT Run:** `v3_indic_counsel_sft_1500.jsonl` -> `Improve Data Quality` (`Instruction dataset`, `Reasoning traces`, `Hallucination mitigation`, `Deduplication`, `Prompt rephrase`, `Extensive`, Blueprint from `blueprint/counseling_policies.json`, Expansion OFF) -> `AutoScientist` (`12K–15K Same Domain + 10K–12K Other Domains`, `Full SFT`, `8x H100`).
- **DPO Run:** `v3_dpo_12k_seat_sathi.jsonl` -> `Preference pairs` -> `AutoScientist` (`Alignment / DPO`, `>= 12,000` effective pairs).
- **Multilingual Localization Burn (SeatSathi / HF only):** `Expand` (`Same Task` only, `0` diversity) + `Localize` across `hi, kn, ta, te, mr, bn, ml, gu`.

### Screen 3: Inside `Improve Data Quality` -> Expand Dataset?
Adaption asks: *"Do you want to expand your dataset?"*
- **`No` (Right Card — Recommended for SFT & DPO leaderboard runs):** Keeps exact uploaded size (`1,500` rows) and applies pure quality enhancement (`Reasoning traces`, `Hallucination mitigation`, `Extensive`, Blueprint) with zero `domain-diversity` pollution.
- **`Yes` (Left Card):** Only use when intentionally doing a multilingual localization / synthetic scale pass (keep `domain-diversity` low or `0`).

### Screen 4: Brand Guidelines / Global Constraints?
Adaption asks: *"Do you want to add brand guidelines or global constraints?"*
- **`Yes` (Left Card — Always use for `v3`):** Unlocks `Extensive` response length, `Hallucination mitigation`, and SeatSathi Blueprint constraints (zero guessed cutoffs, strict KEA Choice 1/2/3/4 accuracy, quota segregation `2AG` vs `2AK`/`2AR`, and Indic legal term preservation).

### Screen 5: `mapping` Step (6-step pipeline: `questionnaire -> mapping -> evaluate -> recipes -> blueprint -> summary`)
- `Single turn`
- `Prompt` = `instruction`
- `Context` = `None` (`I don't have context` checked)
- `Completion` = `response`
- Click **`Continue ->`** to proceed to `evaluate`.

### Screen 6: `evaluate` Step (Baseline Diagnosis)
- Shows `Domain` (`Academic-education 100%`), `Language`, `Tone` (`Analytical/Informative/Helpful`), avg prompt/completion length, and baseline **Quality Grade** (`C`, `7/10`, `15.6%` percentile on raw `v3_indic_counsel_sft_1500.jsonl`).
- Click **`Continue ->`** to apply quality **`recipes`** (`Reasoning traces`, `Prompt rephrase`, `Hallucination mitigation`, etc.) and raise grade before training.

### Screen 7: `recipes` Step ("Let's start adapting")
Available toggles:
- Left: `Prompt Rephrase`, `Prompt Deduplication` (default ON), `Prompt Metadata Injection`, `House Special` (default ON)
- Right: `Reasoning traces`, `Hallucination mitigation`, `Checklist verification`, `Code verification` (Coming soon)
- **Recommended for `v3` SFT:** Keep `Prompt Deduplication` + `House Special` **ON**, and turn **ON** `Prompt Rephrase`, `Reasoning traces`, `Hallucination mitigation` (plus `Checklist verification` / `Prompt Metadata Injection` if clickable). Click **`Continue ->`** to `blueprint`.

### Screen 8: `blueprint` Step ("Custom settings")
- Paste the SeatSathi system preamble + attach `blueprint/counseling_policies.json` (via `+`) if desired, explicitly specifying **Extensive multi-step analytical length**, **Zero-Hallucination Cutoff Policy**, **Quota Segregation**, **KEA/JoSAA/NEET Bylaws**, **Tool Call Integrity**, and **Indic Legal Term Preservation**.
- Click **`Generate ->`** to let Adaption compile the custom Blueprint rules, then proceed to **`summary`**.

### Screen 9: `blueprint` (`/control-brand` Controls)
- Generated Blueprint appears under **Your Blueprint**.
- **Length:** Click **`Extensive`** (exceeds raw `193.0 words` baseline with deep reasoning).
- **Hallucination mitigation:** Toggle **ON**.
- Click **`Continue ->`** to reach **`summary`** (credit estimate & launch).

### Screen 10: `summary` Step (Cost & Launch)
- **`Improve Data Quality` (No Expansion, `1,500` rows):** Costs only **`15 Credits`** (`0.01 credit/row`) — ultra-cheap way to turn `Grade C` raw seeds into `Grade A` `Enhanced` rows with `Reasoning traces`, `Hallucination mitigation`, and `Extensive` Blueprint before AutoScientist!
- Click **`Launch ->`**.

### Screen 5B: `mapping` Step for `Preference pairs` (`v3_dpo_12k_seat_sathi.jsonl`)
- Adaption auto-maps `Prompt` = `prompt`, `Context` = `None` (`I don't have context`), `Completion` = `chosen` (while preserving your `rejected`, `category`, and `language` columns in the dataset).
- Click **`Continue ->`** to proceed to `evaluate`.
- **`Improve Data Quality -> Preference pairs` (`12,000` rows):** Costs **`120 Credits`** (`0.01 credit/row`).

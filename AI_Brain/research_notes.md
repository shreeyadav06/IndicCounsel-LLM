# Unified AI Brain: Research Notes, Logs & Architecture Dossier
Project: IndicCounsel-LLM (Adaptive Intelligence Challenge)
Repo: https://github.com/shreeyadav06/Adaptive-Intelligence-Challenge.git
Maintained for: Shree Yadav
Last Updated: 2026-11-23T22:41:00+05:30

---

## 1. Hackathon & Platform Intelligence
- **Event**: Adaptive Intelligence Challenge by Adaption Labs on HackCulture.
- **Deadline**: December 17, 2026.
- **Weekly Challenges**:
  - Week 1: Nov 23 - Nov 28, 2026
  - Week 2: Nov 29 - Dec 05, 2026
  - Week 3: Dec 06 - Dec 12, 2026
  - Win Criteria: Top token utilization on Adaption + LinkedIn showcase post.
- **Platform Architecture (Adaption Labs)**:
  - Co-founders: Sara Hooker (ex-Head of Cohere For AI / Aya Project) & Sudip Roy.
  - Core Stack: `Forge` (unstructured doc extraction), `Blueprint` (rule/policy enforcement), `Expand` (242 language scaling), `AutoScientist` (closed-loop automated training), `Visualize` (data clustering).
  - Model Registry & Token Costs:
    - `DeepSeek V4 Flash` (Text): 0.14 credits / 1M tokens (Ultra token-volume efficient).
    - `Gemma 4 26B A4B Instruct` (Multimodal): 0.26 credits / 1M tokens (Optimal for Vision + Text + Tool Calling).
    - `Qwen 3.8 27B` (Multimodal): 1.25 credits / 1M tokens.
    - `Nemotron-SEA-LION-v4.8-120B-A12B` (Text): 0.45 credits / 1M tokens.

---

## 2. SeatSathi Codebase & Ground-Truth Cutoff Assets
Location: `C:\Users\shree\OneDrive\Desktop\New folder (2)\seatsathi github upload`
Local Repository Ingestion: `data/raw_pdfs/` and `data/extracted/`

### A. Raw Official Cutoff PDFs Ingested (29 PDFs Total)
- **KCET (KEA) - 18 Cutoff PDFs in `data/raw_pdfs/kcet/`**:
  - `KCET Engineering 2021 r1/r2/r3 cutoff.pdf`
  - `KCET Engineering 2022 r1/r2/r3 cutoff.pdf`
  - `KCET Engineering 2023 r1/r2/r3 cutoff.pdf`
  - `KCET 2024 r1/r2/r3 cutoff.pdf`
  - `KCET 2025 r1/r2/r3 cutoff.pdf`
  - `KCET 2026 r1/r2/r3 cutoff.pdf`
- **COMEDK - 11 Cutoff PDFs in `data/raw_pdfs/comedk/`**:
  - `ComedK 2024 round1, round2 phase1, round2 phase2, round3.pdf`
  - `ComedK 2025 round1, round2, round3.pdf`
  - `ComedK 2026 round1, round2, round3, round4.pdf`
- **Extracted Coordinate Datasets in `data/extracted/`**:
  - `extracted_cutoffs.json` (783 KB structured college cutoff records)
  - 9 raw text coordinate files: `2024_R1-R3_raw.txt`, `2025_R1-R3_raw.txt`, `2026_R1-R3_raw.txt`
- **Master Knowledge Dossier**:
  - `data/EXAM_INFORMATION_DOSSIER.md` documenting detailed counseling bylaws, choice rules, and eligibility for KCET, COMEDK, JEE, and NEET UG.

### B. Exam Counseling Bylaws & Rules
1. **KCET**: Mock Allotment -> Round 1 -> Round 2 -> Second Extended Round. KEA 4-Choice rules (Choice 1 Freeze, Choice 2 Hold & Upgrade, Choice 3 Reject & Upgrade, Choice 4 Quit). 30+ category codes (`GM`, `1G/K/R`, `2AG/K/R`, `2BG/K/R`, `3AG/K/R`, `3BG/K/R`, `SCG/K/R`, `STG/K/R`, `S1G-S4G`, `EWG/K/R`, `SNQ`, `371J HKR`).
2. **COMEDK**: Centralized single-window counseling for 190+ private colleges across All-India (`GM`) and Karnataka (`KKR`).
3. **JEE (JoSAA / CSAB)**: 6 rounds JoSAA + 2 CSAB special rounds. Home State (50% in NITs) vs Other State (50%).
4. **NEET UG**: 15% All India Quota (MCC) + 85% State Quota.

---

## 3. Product Specification: Multimodal Agentic AI Variant
Not a basic voice wrapper. An **Agentic, Multimodal, Multilingual Sovereign Admission Intelligence**:

### A. Multimodal Input
1. **Voice Input**: Real-time microphone audio stream via WebRTC / LiveKit.
2. **Text Chat Input**: Silent/Library mode for quiet environments (instant keyboard toggle).
3. **Document/Vision Input**: Image upload of student KCET/COMEDK/JEE rank cards, verification slips, or seat matrix screenshots.

### B. Multimodal Output
1. **Voice Output**: Natural audio speech stream in chosen language.
2. **Interactive UI Cards**: React recommendation cards tagged Safe / Moderate / Reach with college codes (`[E005]`, `[E006]`).
3. **Dynamic Visual Charts**: Cutoff rank trend graphs across rounds (Round 1 vs Round 2 vs Round 3).
4. **Exportable Artifact**: Downloadable PDF/CSV option-entry preference list tailored to student rank.

### C. Agentic Tool Suite
1. `tool_web_search`: Live search for real-time KEA/COMEDK portal updates, counseling dates, and circulars.
2. `tool_cutoff_db`: Deterministic SQL/IndexedDB cutoff queries for exact historical closing ranks.
3. `tool_scorecard_ocr`: Visual information extraction from uploaded scorecard images.
4. `tool_option_generator`: Generates optimized priority-ranked choice lists following KEA rules.

### D. Multilingual Matrix (8 Indian Languages)
Kannada (state primary), Hindi (national primary), Tamil, Telugu, Marathi, Malayalam, Bengali, English.

---

## 6. Week 1 Adaption Platform Execution (2026-11-26 / 2026-11-27)
- **Starting Balance**: 1,250 Credits.
- **Job 1 (`indic_counsel_seed`)**:
  - Dataset ID: `16570efe-e699-4e7c-81f6-680f63f5a018`
  - Seed: `data/forge/adaption_seed_500.jsonl` (500 flat-schema rows; initial Eval Grade B 7/10).
  - Recipes: Prompt Deduplication, House Special, Reasoning Traces, Hallucination Mitigation, Checklist Verification.
  - Blueprint: 5 rules pasted & generated.
  - Expand + Localize: 8,000 similar + 5,000 domain + 2,000 general + India (English, Hindi, Kannada, Tamil, Telugu, Marathi) → **15,500 rows**.
  - Cost: **161 Credits**.
- **Job 2 (`indic_counseling_knowledge_base`)**:
  - Dataset ID: `5c74a652-d547-418e-86f2-c6a77b192448`
  - Seed: `data/forge/exam_bylaws_all_4_exams.txt` (KCET, COMEDK, JEE JoSAA/CSAB, NEET UG MCC bylaws; Eval **Grade A 10/10**).
  - Blueprint: `# Identity` + Length `Detailed` + Hallucination Mitigation ON.
  - Expand + Localize: **9,001 rows** across India (Hindi, Kannada, Tamil, Telugu).
  - Cost: **91 Credits**.
- **Week 1 Totals**: **252 Credits spent**, **24,501 total rows**, **998 Credits remaining** for Weeks 2–3 + AutoScientist.

## 5. Week 1 Execution Milestone: Forge & Blueprint Verification
- Canonical Cutoff Dataset: `data/forge/canonical_cutoffs.json` (30,301 verified ground-truth records).
- Blueprint Policy Rules: `blueprint/counseling_policies.json` with 5 strict rules (`BP_ZERO_HALLUCINATION_CUTOFF`, `BP_CATEGORY_PRECISION`, `BP_KEA_CHOICE_EXPLANATION`, `BP_TOOL_CALLING_TRIGGER`, `BP_MULTILINGUAL_FIDELITY`).
- Automated Policy Linter: `blueprint/policy_linter.py`.
- Approach 2 Multi-Scenario Dataset: `data/forge/multiscenario_expand_dataset.jsonl` (11,000 verified samples).
  - Profile Counseling: 40% (4,000 samples)
  - Tactical Bylaws: 25% (2,500 samples)
  - Agentic Tool Triggers: 20% (2,000 samples)
  - Direct Cutoff Precision: 15% (1,500 samples)
  - Regional Kannada Grounding: 1,000 samples
- **Verification Evidence**: `python tests/test_blueprint_audit.py` passed with **100.00% compliance** across all 11,000 records. Zero policy violations detected.
- **Base Model**: `Gemma 4 26B A4B Instruct` (Multimodal, 0.26 credits/1M tokens).
- **Adaptive Data: Forge**: Structured extraction of raw cutoff PDFs + KEA circulars.
- **Adaptive Data: Blueprint**: Zero-hallucination rank policies, tool calling schemas, KEA choice rules.
- **Adaptive Data: Expand**: 10,000+ synthetic multi-turn multimodal dialogues across 8 languages.
- **AutoScientist**: Co-optimize data mixture, learning rate, and LoRA rank for Tool Calling & Cutoff Exact Match.
- **Visualize**: Audit semantic clusters, language balance, and category representations.
- **Release**: Model weights & dataset openly released on Hugging Face and Kaggle.
- **Benchmark**: `IndicCounsel-Bench` (250 questions covering text, vision, tools, and voice transcripts).


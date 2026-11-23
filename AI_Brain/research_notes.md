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

### A. Raw Official Cutoff PDFs
- **KCET (KEA)**: 2021, 2022, 2023, 2024 Rounds 1, 2, and 3 engineering cutoffs.
- **COMEDK**: 2024, 2025, 2026 Rounds 1, 2 (Phases 1 & 2), 3, and 4 cutoffs.
- **Pre-parsed Data**: `scripts/extracted_cutoffs.json` (783 KB) and `scripts/*_raw.txt`.
- **Parsing Engines**:
  - `extract2026CutoffsCoordinate.mjs`: Coordinate boundary detection (`pdfjs-dist`).
  - `parse-comedk-pdfs.py`: Table extractor (`pdfplumber`).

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

## 4. Adaption Platform Recipe
- **Base Model**: `Gemma 4 26B A4B Instruct` (Multimodal, 0.26 credits/1M tokens).
- **Adaptive Data: Forge**: Structured extraction of raw cutoff PDFs + KEA circulars.
- **Adaptive Data: Blueprint**: Zero-hallucination rank policies, tool calling schemas, KEA choice rules.
- **Adaptive Data: Expand**: 10,000+ synthetic multi-turn multimodal dialogues across 8 languages.
- **AutoScientist**: Co-optimize data mixture, learning rate, and LoRA rank for Tool Calling & Cutoff Exact Match.
- **Visualize**: Audit semantic clusters, language balance, and category representations.
- **Release**: Model weights & dataset openly released on Hugging Face and Kaggle.
- **Benchmark**: `IndicCounsel-Bench` (250 questions covering text, vision, tools, and voice transcripts).


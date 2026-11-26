# 🏆 Adaptive Intelligence Challenge: Weekly Victory Checklist & Progress Tracker

> **Mission**: Win 1st prize in all 3 Weekly Challenges AND take 1st place in the Grand Final Submission on December 17, 2026.  
> **Repository**: [github.com/shreeyadav06/Adaptive-Intelligence-Challenge](https://github.com/shreeyadav06/Adaptive-Intelligence-Challenge.git)  
> **Total Credits Budget**: 1,000 Adaption Credits  
> **Projected Token Volume**: ~4.73 Billion Tokens  

## 🤖 Automated User-Approval Protocol
Every item on this checklist is automatically updated by the AI agent upon your approval:
1. When a task is completed, the agent requests your review.
2. Upon your approval ("Approved", "Proceed", "Looks good", etc.), the agent automatically flips `[ ]` to `[x]`, updates the dashboard stats, and pushes the commit directly to GitHub (`origin main`).
3. No manual markdown editing needed.

---

## 📊 Live Progress Dashboard

| Milestone | Window | Credit Budget | Token Target | LinkedIn Post Status | Weekly Prize Status | Grand Hackathon Status |
|---|---|---|---|---|---|---|
| **Week 1** | Nov 23 - Nov 28 | 252 / 250 credits | 24,501 rows (Expanding) | ⏳ Ready to Post (Nov 27) | 🟡 Awaiting LinkedIn Post | — |
| **Week 2** | Nov 29 - Dec 05 | 350 credits | ~1.35B tokens | ⏳ Drafted (Ready for Dec 04) | ⚪ Upcoming | — |
| **Week 3** | Dec 06 - Dec 12 | 350 credits | ~1.35B tokens | ⏳ Drafted (Ready for Dec 11) | ⚪ Upcoming | — |
| **Final Release** | Dec 13 - Dec 17 | 50 credits | ~250M tokens | ⏳ Drafted | — | ⚪ Target: 1st Prize |

---

## 🗓️ Week 1: Data Ingestion & Multilingual Scaling (Nov 23 – Nov 28)
**Weekly Goal**: Maximize token throughput via PDF extraction & synthetic multilingual dialogue generation to **WIN WEEK 1 GOODIES**.

### Checklist:
- [x] **Kickoff & Architecture**: Finalize `IndicCounsel-LLM` system design (Multimodal + Agentic + Multilingual). *(Approved by User)*
- [x] **Git Repository Setup**: Push `README.md`, `AI_Brain/`, and `docs/IMPLEMENTATION_PLAN.md` to GitHub. *(Approved by User)*
- [x] **Exam Data & PDF Ingestion**:
  - [x] Uncovered and organized 18 KCET Engineering cutoff PDFs (2021–2024 Rounds 1–3) into `data/raw_pdfs/kcet/`.
  - [x] Uncovered and organized 11 COMEDK cutoff PDFs (2024–2026 Rounds 1–4) into `data/raw_pdfs/comedk/`.
  - [x] Downloaded official JEE & JoSAA Business Rules & Schedules (3 PDFs) into `data/raw_pdfs/jee_josaa/`.
  - [x] Downloaded official MCC NEET UG Counselling Bulletins & Cutoffs (3 PDFs) into `data/raw_pdfs/neet/`.
  - [x] Downloaded official full JEE Main (6.1MB) and NEET UG (3.5MB) Information Bulletins from S3WaaS.
  - [x] Migrated pre-parsed coordinate text streams (`*_raw.txt`) and `extracted_cutoffs.json` into `data/extracted/`.
  - [x] Compiled `data/EXAM_INFORMATION_DOSSIER.md` covering bylaws, eligibility, and counseling algorithms for KCET, COMEDK, JEE (JoSAA/CSAB), and NEET UG.
- [x] **Blueprint Policy Deployment & Verification**:
  - [x] Formalized `blueprint/counseling_policies.json` with 5 zero-hallucination penalty rules.
  - [x] Built automated linter engine `blueprint/policy_linter.py`.
  - [x] Validated 100% compliance across 11,000 synthesized records (`tests/test_blueprint_audit.py`).
- [x] **Expand Multi-Scenario Synthesis (Approach 2)**:
  - [x] Extracted 30,301 canonical ground-truth cutoffs via `scripts/forge_pipeline.py`.
  - [x] Generated 11,000 training records across 4 archetypes: Profile Counseling (40%), Tactical Bylaws (25%), Agentic Tool Calling (20%), Direct Precision (15%).
  - [x] Injected 1,000 Kannada regional grounding dialogues into `data/forge/multiscenario_expand_dataset.jsonl`.
- [ ] **LinkedIn Post #1 (Friday, Nov 27)**:
  - [ ] Take screenshots of Forge PDF parsing & Expand language coverage.
  - [ ] Publish pre-drafted Post #1 tagging `@Adaption Labs` and `@HackCulture`.
  - [ ] Submit LinkedIn URL to hackathon organizers.

---

## 🗓️ Week 2: AutoScientist Co-Optimization & Visualize Audit (Nov 29 – Dec 05)
**Weekly Goal**: Run closed-loop AutoScientist hyperparameter and data mixture training to **WIN WEEK 2 GOODIES**.

### Checklist:
- [ ] **Visualize Cluster Audit**:
  - [ ] Open **Visualize** on Adaption dashboard to inspect synthetic dataset clusters.
  - [ ] Verify balanced coverage across KCET vs COMEDK and regional reservation quotas.
  - [ ] Remove semantic outliers and low-resource language distortion artifacts.
- [ ] **AutoScientist Training Run**:
  - [ ] Select base model: **`Gemma 4 26B A4B Instruct`** (Multimodal, 0.26 credits/1M tokens).
  - [ ] Set optimization objective: *Cutoff Exact Match + Tool Calling Precision*.
  - [ ] Run automated LoRA rank/alpha and learning rate search loop.
  - [ ] Burn targeted ~350 credits to clock ~1.35 Billion tokens on Adaption leaderboard.
- [ ] **Intermediate Checkpoint Verification**:
  - [ ] Download intermediate adapter weights to free Kaggle T4 notebook.
  - [ ] Run test queries for basic hallucination checks in Kannada and English.
- [ ] **LinkedIn Post #2 (Friday, Dec 04)**:
  - [ ] Export training loss curves and Visualize cluster graphs.
  - [ ] Publish pre-drafted Post #2 detailing automated optimization with AutoScientist.
  - [ ] Submit LinkedIn URL to organizers.

---

## 🗓️ Week 3: Benchmarking & Open Weights Packaging (Dec 06 – Dec 12)
**Weekly Goal**: Complete held-out benchmark and open-source release on HF & Kaggle to **WIN WEEK 3 GOODIES**.

### Checklist:
- [ ] **IndicCounsel-Bench Construction**:
  - [ ] Compile 250 ground-truth questions:
    - 100 Exact Cutoff Lookups across multiple years/rounds.
    - 50 Scorecard OCR test images (Application No, Rank, Category).
    - 50 KEA Choice 1-4 decision logic scenarios.
    - 50 Multilingual voice transcripts (Kannada, Hindi, Tamil, Telugu).
- [ ] **Empirical Benchmark Run**:
  - [ ] Run `python tests/evaluate_benchmark.py` on Kaggle T4 GPU.
  - [ ] Verify delta: `IndicCounsel-LLM` (>90% accuracy) vs Base Model (<35% accuracy).
  - [ ] Confirm hallucination rate drops below 3%.
- [ ] **Open Weights Release**:
  - [ ] Upload final model weights to **Hugging Face** (`shreeyadav06/indic-counsel-llm`).
  - [ ] Upload dataset to **Hugging Face** (`shreeyadav06/indic-counsel-data`).
  - [ ] Create public **Kaggle Model & Demo Notebook**.
  - [ ] Write publication-grade Model Card with evaluation tables and ethical considerations.
- [ ] **LinkedIn Post #3 (Friday, Dec 11)**:
  - [ ] Publish pre-drafted Post #3 announcing open weights release and benchmark metrics.
  - [ ] Submit LinkedIn URL to organizers.

---

## 🏁 Final Sprint: UI Assembly & Grand Submission (Dec 13 – Dec 17)
**Goal**: Lock in the **1ST PRIZE GRAND CHAMPIONSHIP** before December 17 deadline.

### Checklist:
- [ ] **Frontend Integration**:
  - [ ] Hook `IndicCounsel-LLM` API endpoint into SeatSathi React frontend.
  - [ ] Verify **Voice Mode**: Sub-500ms voice turnaround with audio waveform.
  - [ ] Verify **Silent Library Mode**: Instant keyboard chat with clickable college cards.
  - [ ] Verify **Scorecard Upload**: Drag-and-drop rank card image OCR.
  - [ ] Verify **Live Search Tool**: Real-time KEA portal circular updates.
- [ ] **Video Demonstration**:
  - [ ] Record high-production 2-minute walkthrough showing:
    1. Scorecard upload and auto-detection.
    2. Real-time voice counseling in Kannada.
    3. Silent chat in library mode with dynamic cutoff charts.
    4. One-click option-entry PDF download.
  - [ ] Upload to YouTube / Loom.
- [ ] **Final HackCulture Submission Dossier**:
  - [ ] Brief project description & problem statement.
  - [ ] Hugging Face Model & Dataset links.
  - [ ] Kaggle Model & Notebook links.
  - [ ] GitHub repository link.
  - [ ] Video demo link.
  - [ ] Links to all 3 weekly LinkedIn showcase posts.


# IndicCounsel-LLM: Sovereign Multilingual & Agentic Admission Intelligence

Submission for the **Adaptive Intelligence Challenge** (Adaption Labs & HackCulture).

## Overview
`IndicCounsel-LLM` is an open-weights, domain-adapted reasoning model built as the new core intelligence for **SeatSathi** ([Live App](https://seat-sathi.vercel.app/) | [Original Repo](https://github.com/shreeyadav06/seatsathi)). It replaces monolithic API dependencies with a specialized, zero-hallucination model covering **KCET, COMEDK, JEE (JoSAA/CSAB), and NEET UG (MCC)** across **Voice Mode**, **Silent Library Chat Mode**, **Scorecard Vision OCR**, and **Agentic Web Search**.

## Current Progress (Week 1 Complete)

### 1. Ground-Truth Data & Exam Bylaws
- **37 Official Raw PDFs** ingested into `data/raw_pdfs/`:
  - **KCET (KEA)**: 18 cutoff PDFs (2021-2026, Rounds 1-3).
  - **COMEDK UGET**: 11 cutoff PDFs (2024-2026, Rounds 1-4).
  - **JEE (Main & JoSAA)**: NTA JEE Main Information Bulletin, JoSAA 2026 Business Rules, Seat Allocation Schedule, and IIT rules.
  - **NEET UG (NTA & MCC)**: NTA NEET UG Information Bulletin, MCC Counselling Bulletin, Seat Matrix, and Stray Vacancy cutoffs.
- **Exam Information Dossier**: Compiled eligibility clauses, reservation matrices (GM, 1G, 2AG/2AK/2AR, 371J HKR, SNQ, JoSAA HS/OS, MCC AIQ), and seat allotment choice rules in `data/EXAM_INFORMATION_DOSSIER.md`.

### 2. Forge Pipeline & Blueprint Verification
- **Canonical Extraction**: Parsed 30,301 ground-truth cutoff records into `data/forge/canonical_cutoffs.json` via `scripts/forge_pipeline.py`.
- **Multi-Scenario Dataset**: Synthesized 11,000 SFT pairs (`data/forge/multiscenario_expand_dataset.jsonl`) across Profile Counseling (40%), Tactical Bylaws (25%), Agentic Tool Triggers (20%), Direct Precision (15%), plus 1,000 Kannada grounding dialogues.
- **Blueprint Policy Engine**: Formalized 5 zero-hallucination rules in `blueprint/counseling_policies.json` and verified **100.00% compliance** (0 violations across 11,000 records) using `tests/test_blueprint_audit.py`.

### 3. Adaption Platform Runs
- **`indic_counsel_seed`**: Uploaded 500 balanced flat-schema seeds (`data/forge/adaption_seed_500.jsonl`). Enabled House Special, Prompt Deduplication, Reasoning Traces, Hallucination Mitigation, and Checklist Verification. Expanded and localized to **15,500 rows** across India (English, Hindi, Kannada, Tamil, Telugu, Marathi).
- **`indic_counseling_knowledge_base`**: Uploaded multi-exam bylaws (`data/forge/exam_bylaws_all_4_exams.txt`), achieving a **10/10 Grade A** data evaluation score. Configured Blueprint length (`Detailed`) and Hallucination Mitigation, expanding to **9,001 localized rows**.

## Repository Structure
```text
.
├── AI_Brain/               # Persistent research notes and session logs
├── blueprint/              # Policy JSON rules and automated compliance linter
├── data/
│   ├── extracted/          # Pre-parsed coordinate text dumps and JSON cutoffs
│   ├── forge/              # Canonical cutoffs, SFT pairs, and Adaption seed files
│   ├── raw_pdfs/           # Official PDFs for KCET, COMEDK, JEE/JoSAA, and NEET
│   └── EXAM_INFORMATION_DOSSIER.md
├── docs/                   # Master architecture and implementation plan
├── scripts/                # PDF downloaders, Forge parsers, and Expand generators
└── tests/                  # Automated Blueprint compliance audit suite
```

## Upcoming Milestones
- **Week 2 (Nov 29 - Dec 05)**: AutoScientist hyperparameter & data-mixture co-optimization (`Gemma 4 26B A4B Instruct`), Visualize cluster auditing, and Kaggle T4 inference checks.
- **Week 3 (Dec 06 - Dec 12)**: `IndicCounsel-Bench` evaluation (250 held-out multimodal & multilingual questions) and open-weights release on Hugging Face and Kaggle.
- **Final Release (Dec 13 - Dec 17)**: Dual-mode Voice + Silent Library frontend integration and final HackCulture submission.

## License
Licensed under the [Apache License 2.0](LICENSE).

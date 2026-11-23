# Session — 2026-11-23 — Adaptive Intelligence Challenge Kickoff
#ai-brain #hackathon #adaption-labs #multilingual-llm #indic-ai
Timestamp: 2026-11-23T22:28:00+05:30

Related:: [[MOC]]

## 1. Context & Platform Intelligence
- **Hackathon**: Adaptive Intelligence Challenge hosted by Adaption Labs on HackCulture.
- **Platform Leadership**: Adaption Labs co-founded by Sara Hooker (ex-Head of Cohere For AI, Aya Project lead, ex-Google Brain) and Sudip Roy.
- **Core Platform Stack**:
  - `Forge`: PDF/document to clean SFT/DPO training data parser.
  - `Blueprint`: Explicit data-layer policy & rule enforcement (penalty learning for hallucinations/violations).
  - `Expand`: Seed-to-scale synthetic data multiplier + 242 language localization.
  - `AutoScientist`: Autonomous training loop co-optimizing data recipes and hyperparameters.
  - `Visualize`: Row-level data exploration and semantic clustering.
- **Model Registry & Credit Economics**:
  - Available Credits: 1,000 credits.
  - `DeepSeek V4 Flash`: 0.14 credits / 1M tokens (optimal for high token volume).
  - `Gemma 4 26B A4B Instruct`: 0.26 credits / 1M tokens.
  - `Nemotron-SEA-LION-v4.8-120B-A12B`: 0.45 credits / 1M tokens.

## 2. Decisions & Problem Statement Analysis
- **Alternative 1 Rejected**: AI Code Security / Vulnerability Hardening.
  - *Reasoning*: Saturated hackathon category. Does not naturally leverage Adaption's marquee feature `Expand` (242 languages).
- **Selected Direction**: `IndicCounsel-LLM` (Evolution of Seedsati).
  - *Reasoning*: Exceptional alignment with Sara Hooker's multilingual AI research legacy. Solves real-world Indian entrance exam chaos (KCET, COMEDK, NEET, JEE) where base LLMs fail and hallucinate rank cutoffs 60%+ of the time.
  - *Data Strategy*:
    - `Forge`: Parse dense KCET & COMEDK seat allotment matrices and cutoff tables.
    - `Blueprint`: Zero-hallucination constraint on ranks, rounds, and reservation categories (General, 2A, 2B, 3A, 3B, SC, ST, HK).
    - `Expand`: Generate high-fidelity counseling dialogues across Kannada, Hindi, Tamil, Telugu, Marathi, Bengali, Malayalam, and English.
- **Evaluation Strategy**:
  - Must not be a generic chatbot.
  - Develop `IndicCounsel-Bench`: Held-out 200-question benchmark with ground-truth verification of cutoff numbers, eligibility logic, and category quota math to prove measurable delta over base model.

## 3. Weekly Challenge Gameplan
- **Week 1 (Nov 23 - Nov 28)**: Maximize token processing on Adaption via Forge extraction and Expand synthesis using `DeepSeek V4 Flash`. Post LinkedIn Update #1.
- **Week 2 (Nov 29 - Dec 05)**: Run AutoScientist optimization iterations. Visualize data clusters. Post LinkedIn Update #2.
- **Week 3 (Dec 06 - Dec 12)**: Benchmark evaluation, model weights export to Kaggle/HF. Post LinkedIn Update #3.

## 4. Built / Changed
- Initialized Git repository on `main` branch.
- Configured remote: `https://github.com/shreeyadav06/Adaptive-Intelligence-Challenge.git`.
- Created `README.md` and `AI_Brain/` Obsidian-compatible knowledge base.

## 5. Open / Next
- [ ] Push kickoff commits to GitHub repository.
- [ ] Author formal Implementation Plan artifact.
- [ ] Ingest sample KCET / COMEDK cutoff PDFs into Adaption Forge.


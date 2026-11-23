# IndicCounsel-LLM: Sovereign Multilingual Admission & Cutoff Intelligence

Official Submission for the **Adaptive Intelligence Challenge** (by Adaption Labs & HackCulture).

## 🎯 Overview
`IndicCounsel-LLM` is an open-weights, domain-adapted reasoning model tailored for India's high-stakes entrance exams (KCET, COMEDK, JEE, NEET). It solves the chronic hallucination problem in college seat allocation, category-wise reservation quota reasoning, and rank cutoff verification across 8+ Indian languages.

Built end-to-end on **Adaption**:
- **Adaptive Data**:
  - `Forge`: Automated structural parsing of raw, multi-column government PDF cutoff sheets and reservation seat matrices.
  - `Blueprint`: Strict behavioral guardrails enforcing zero-hallucination cutoff bounds, mandatory round citations, and anti-misleading admission policies.
  - `Expand`: Synthetic data expansion and localization into Kannada, Hindi, Tamil, Telugu, Marathi, Bengali, Malayalam, and English.
- **AutoScientist**: Automated hyperparameter and data mixture co-optimization.
- **Visualize**: Cluster analysis of student counseling intents and multilingual edge cases.
- **Open Release**: Model weights and dataset openly published on Hugging Face and Kaggle.
- **Evaluation**: Benchmarked against frontier baselines on `IndicCounsel-Bench`.

---

## 📅 Hackathon Milestones
- **Week 1 (Nov 23 - Nov 28, 2026)**: Ingest government cutoffs via Forge, construct Blueprint policy, run Expand across Indian languages.
- **Week 2 (Nov 29 - Dec 05, 2026)**: AutoScientist training runs, Visualize cluster auditing, Kaggle T4 inference validation.
- **Week 3 (Dec 06 - Dec 12, 2026)**: IndicCounsel-Bench evaluation, Hugging Face / Kaggle model card packaging.
- **Final Submission (Dec 17, 2026)**: Release weights, benchmark results, and voice interface demonstration.

---

## 🧠 Brain & Research Logs
See [`AI_Brain/`](AI_Brain/MOC.md) for persistent research notes, platform cost analysis, and architectural decisions.


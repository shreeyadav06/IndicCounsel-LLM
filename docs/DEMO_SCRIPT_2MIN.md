# IndicCounsel-LLM + SeatSathi: 2-Minute Grand Finale Demo Script

> **Target Length:** `~1:55` (fits Loom / YouTube Shorts / HackCulture judging limits cleanly).  
> **Visual Assets Already Ready:** Open `seatsathi github upload\SeatSathi_Landing_Page.png`, `SeatSathi_Voice_Agent.png`, `SeatSathi_System_Flow_Visual.jpg`, browser tabs (`seat-sathi.vercel.app`, Hugging Face `IndicCounsel-Gemma4-31B-LoRA`, Kaggle eval logs), and your local terminal.

---

## Shot-by-Shot Rundown

### `[0:00 – 0:25]` Hook & Real Student Failure (`25s`)
- **On Screen:** `https://seat-sathi.vercel.app/` + quick flash of a 300-page KCET/COMEDK PDF inside `data/raw_pdfs/`.
- **Voiceover:**
  > "Indian engineering and medical admissions run across 300-page PDFs, state reservations like `2AG` and `371J`, and strict KEA Choice 1 to 4 traps. If a student picks Choice 3 thinking it holds their seat, they lose it permanently. Standard LLMs guess cutoffs and hallucinate rules."

### `[0:25 – 0:55]` Data & Adaption AutoScientist Pipeline (`30s`)
- **On Screen:** Architecture graphic (`SeatSathi_System_Flow_Visual.jpg`) -> terminal running `python tests/test_blueprint_audit.py` + `tests/test_kaggle_eval.py`.
- **Voiceover:**
  > "To replace expensive API guesswork, we built `IndicCounsel-LLM` on 37 official KCET, COMEDK, JoSAA, and MCC bulletins—extracting 30,301 verified cutoffs enforced by an automated zero-hallucination policy linter. On Adaption Labs, we iteratively refined prompts and chain-of-thought traces up to a Grade A (`9.0/10`) dataset and trained Gemma 4 31B up to a 73.96% AutoScientist win rate."

### `[0:55 – 1:30]` Live Product Integration & Choice 3 Protection (`35s`)
- **On Screen:** `seat-sathi.vercel.app` (Silent Library chat + Rank Predictor / Voice preview) + brief glance at `integration/indic_counsel_worker.ts` running `node --test tests/test_worker.mjs`.
- **Voiceover:**
  > "SeatSathi keeps our verified KCET and COMEDK cutoff dataset (38,151 allotment records across collegeData.json and comedkData.json) client-side for instant filtering and emits structured `<tool_call>` payloads (`find_matching_colleges`, `get_specific_college_cutoff`) through an OpenAI-compatible Cloudflare Worker with automatic failover. If offline data is missing, it refuses safely instead of inventing ranks—and supports 9 Indian languages cleanly."

### `[1:30 – 1:55]` Empirical Kaggle Proof & Open Weights (`25s`)
- **On Screen:** Hugging Face tabs (`shreeyadav06/IndicCounsel-Gemma4-31B-LoRA`, `shreeyadav06/IndicCounsel-Data`) + Kaggle `GPU T4 x2` `IndicCounsel-Bench-250` output logs.
- **Voiceover:**
  > "All 7 datasets, our 250-item held-out benchmark, and our runnable 4-bit LoRA weights are open-source on Hugging Face and reproducible on free Kaggle dual-T4 GPUs—scoring 30/40 (75.0%) in preliminary non-RAG tests (10/10 on bylaws, multilingual consistency, and rank math) against a 0/25 closed-book base baseline. Check the links below to try SeatSathi or run the strict tool-schema and RAG benchmarks yourself."

---

## Pre-Recording 2-Minute Terminal Check
Run this right before hitting Record so your terminal displays clean green checks:
```powershell
python tests/test_kaggle_eval.py
node --test tests/test_worker.mjs
```

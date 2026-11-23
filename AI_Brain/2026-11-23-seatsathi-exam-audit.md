# Session — 2026-11-23 — SeatSathi Codebase & Exam Parsing Engine Audit
#ai-brain #seatsathi #kcet #comedk #data-pipeline #adaption-forge
Timestamp: 2026-11-23T22:36:00+05:30

Related:: [[MOC]], [[2026-11-23-adaptive-intelligence-challenge-kickoff]]

## 1. SeatSathi Repository & Asset Audit
Location: `C:\Users\shree\OneDrive\Desktop\New folder (2)\seatsathi github upload`

### A. Raw Cutoff PDF Assets Uncovered
- **KCET Cutoff PDFs (KEA)**:
  - `KCET 2024 r1 cutoff.pdf`, `KCET 2024 r2 cutoff.pdf`, `KCET 2024 r3 cutoff.pdf`
  - `KCET Engineering 2021 r1/r2/r3 cutoff.pdf`
  - `KCET Engineering 2022 r1/r2/r3 cutoff.pdf`
  - `KCET Engineering 2023 r1/r2/r3 cutoff.pdf`
  - `2024_R1_raw.txt`, `2024_R2_raw.txt`, `2024_R3_raw.txt` (extracted text streams)
  - `2025_R1_raw.txt`, `2025_R2_raw.txt`, `2025_R3_raw.txt`
  - `2026_R1_raw.txt`, `2026_R2_raw.txt`, `2026_R3_raw.txt`
- **COMEDK Cutoff PDFs**:
  - `ComedK 2024 round1.pdf`, `round2 phase1.pdf`, `round2 phase2.pdf`, `round3.pdf`
  - `ComedK 2025 round1.pdf`, `round2.pdf`, `round3.pdf`
  - `ComedK 2026 round1.pdf`, `round2.pdf`, `round3.pdf`, `round4.pdf`
  - `extracted_cutoffs.json` (783 KB structured cutoff database)

### B. Existing Parsing Engines
1. `scripts/extract2026CutoffsCoordinate.mjs`:
   - Uses `pdfjs-dist` legacy text extraction with Y-coordinate bands (`Y in [18, 26]`) and X-coordinate delta tracking (`(item.x - lastX) >= 8`) to detect branch table boundaries.
   - Ingests 30+ category codes (`GM`, `GMK`, `GMR`, `1G/K/R`, `2AG/K/R`, `2BG/K/R`, `3AG/K/R`, `3BG/K/R`, `SCG/K/R`, `STG/K/R`, `S1G-S4G`, `EWG/K/R`, `PHG/K/R`).
2. `scripts/parse-comedk-pdfs.py`:
   - Uses `pdfplumber` to extract COMEDK college tables with `GM` and `KKR` (Kalyana-Karnataka) categories across college codes (`E001` through `E200+`).

### C. Voice Agent & Frontend Stack
- React 18.3 + TypeScript + Vite.
- Real-time voice UI with WebRTC / audio visualizer (`components/Visualizer.tsx`, `services/audioUtils.ts`).
- Rank prediction engine with tolerance bands (`services/rankPredictionEngine.ts`: Safe / Moderate / Reach).

## 2. Exam Counseling Mechanisms & Rules
### 1. KCET (Karnataka Common Entrance Test - KEA)
- **Streams**: Engineering, Agriculture, Veterinary, Architecture, Pharmacy.
- **Rounds**: Mock Allotment -> Round 1 -> Round 2 -> Second Extended Round (Round 3 / Casual Vacancy).
- **Seat Choice Rules**:
  - Choice 1: Satisfied with seat, pay fee, download admission order, exit counseling.
  - Choice 2: Satisfied but wish to participate in next round for higher options; hold current seat.
  - Choice 3: Not satisfied, reject allotted seat, participate in next round for higher options.
  - Choice 4: Not satisfied, quit counseling process completely.
- **Reservation Hierarchy**:
  - General Merit (`GM`), OBC (`Cat-1`, `2A`, `2B`, `3A`, `3B`), SC/ST (`SCG`, `STG`).
  - Sub-quotas: Kannada Medium (`K`), Rural (`R`), Hyderabad-Karnataka / Article 371J (`HKR`), SNQ (Supernumerary Quota / 5% tuition fee waiver).

### 2. COMEDK UGET
- **Scope**: Private engineering colleges across Karnataka for All-India candidates.
- **Rounds**: Round 1, Round 2 (Phase 1 for Karnataka HKR, Phase 2 for General), Round 3, Round 4.
- **Seat Rules**: Centralized choice filling, document verification, seat confirmation fee, surrender windows with penalty rules.

### 3. JEE (Mains & Advanced - JoSAA / CSAB)
- **Scope**: IITs, NITs, IIITs, GFTIs.
- **Rounds**: 6 Rounds JoSAA + 2 CSAB Special Vacancy rounds.
- **Quotas**: Home State (50% NIT seats), Other State (50%), All India (IITs/IIITs), Female Supernumerary.

### 4. NEET UG (Medical - MCC & State Authorities)
- **Scope**: MBBS, BDS, AYUSH.
- **Quotas**: 15% All India Quota (MCC) + 85% State Quota (e.g. KEA in Karnataka).

## 3. Adaption Platform Mapping for the Hackathon
- **Adaptive Data: Forge**:
  - Feed raw PDF cutoffs and text streams into Forge to convert complex tables into structured SFT/DPO JSON reasoning pairs.
- **Adaptive Data: Blueprint**:
  - Enforce official bylaws: Choice 1-4 selection logic, 371J eligibility, zero-tolerance rank hallucination.
- **Adaptive Data: Expand**:
  - Synthesize multilingual dialogues across 8 Indian languages (Kannada, Hindi, Tamil, Telugu, Marathi, Bengali, Malayalam, English).
- **AutoScientist**:
  - Co-optimize training recipe on `DeepSeek V4 Flash` (0.14 credits/1M tokens) or `Gemma 4 26B`.
- **Visualize**:
  - Audit dataset clusters (rank distribution, language parity, category edge cases).
- **IndicCounsel-Bench**:
  - 200 held-out empirical verification questions proving >40% improvement over base frontier models.
- **Front-facing Demo**:
  - Connect trained weights to the existing SeatSathi React/LiveKit voice frontend.


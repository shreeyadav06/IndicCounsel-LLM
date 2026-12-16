# IndicCounsel-LLM + SeatSathi Finale Video & Brag Cut Design Spec

**Date:** 2026-12-16  
**Status:** Approved & Locked (2026-12-16)  
**Target Deadline:** December 17, 2026 (HackCulture × Adaption Labs Grand Finale)  
**Approved Choices:** **Option 1** (HyperFrames `0.10.46` Studio Modular Composition + Live Playwright Captures), **Mix of Concepts 1 + 2 + 3** (**Forensic Split Gazette**), **95s Finale Walkthrough (`finale_demo_95s.mp4`) + 22s Brag Teaser (`brag.mp4`)** — using verified repo metrics first (`0/25` Base, `73.96%` SFT, `71.04%` LoRA, `100%` Blueprint `11,000/11,000`) with `Version #7` patchable upon completion, rendered via Kaggle T4 GPU offload (`notebook799556422b`).

---

## 1. Intent & Why

Produce two flagship, broadcast-grade `1920x1080` (`30fps`) motion films that turn **real product artifacts** (SeatSathi screenshots, live public `seat-sathi.vercel.app` Playwright footage, Adaption Labs AutoScientist `Grade A 9.0` & `73.96%` proof captures, Hugging Face repos, Kaggle `GPU T4 x2` evaluation logs, and local test suites) into an **Awwwards-caliber ("Forensic Split Gazette")** launch story rather than synthetic AI filler slides.

1. **`finale_demo_95s.mp4` (`95.0s`):** Complete HackCulture Grand Finale judging film covering the real KEA `Choice 3` failure trap, verified 37-PDF Forge + `BlueprintPolicyLinter` (`100%`), Adaption AutoScientist co-optimization (`Grade A 9.0`, `73.96%` SFT, `71.04%` LoRA), live SeatSathi 9-language & `<tool_call>` product walkthrough, Base vs LoRA + RAG empirical proof (patchable with Kaggle `Version #7` JSON once finished), and open-weights CTA.
2. **`brag.mp4` (`22.0s` + frame-0 baked `brag.jpg` poster + `share-copy.txt`):** Punchy LinkedIn/X social teaser sharing parameterized modular sub-compositions (`Hook -> Live SeatSathi Reveal -> Split Proof Duel -> Metric Counter Wall CTA`).

---

## 2. Goals, Non-Goals, and Anti-Goals

### Goals
- Reuse **existing verified visual & audio assets** from `../seatsathi github upload/` (`SeatSathi_Landing_Page.png`, `SeatSathi_Voice_Agent.png`, `tests/test-results/tc1..tc6.png`, Apple Keynote waveform/cards CSS mechanics, `happy-beats-business-moves-vol-10-by-ende-dot-app.mp3`), `../clipping/assets/sounds/` (`whoosh.wav`), and Kaggle `notebook799556422b` Editorial Reel motion idioms (frosted cards, rack-focus headline, Bezier curve animation, counter-wall CTA). **Gemini-labeled JPGs (`SeatSathi_System_Flow_Visual.jpg`, `SeatSathi_Gemini_Showcase_Mockup.jpg`) are replaced with crisp HTML/SVG architecture diagrams and CSS device mockups framing `SeatSathi_Landing_Page.png` and `tc2/tc4/tc6`.**
- Capture **real live footage & screenshots** via Playwright (`https://seat-sathi.vercel.app/` public `/` + `/rank-predictor` combined with verified `tc2..tc6` screenshots + animated 9-language worker UI, `https://huggingface.co/shreeyadav06/IndicCounsel-Gemma4-31B-LoRA`, `https://huggingface.co/datasets/shreeyadav06/IndicCounsel-Data`, `https://www.kaggle.com/code/shreehehe/indiccounsel-bench-250-gemma4-31b-lora-eval`, `https://www.kaggle.com/datasets/shreehehe/indiccounsel-data-and-indiccounsel-bench-250`, and `https://github.com/shreeyadav06/IndicCounsel-LLM`) plus privacy-cropped real Adaption Cloud dashboard captures (`media_1797075755696_6c2a7187.jpg`, `media_1796796367027_b18fa3f1.png` — excluding `media_1796743292606_f93972e4.jpg` which leaks credentials).
- Bind Kaggle `Version #7` final metrics dynamically via `video/metrics.json` (and `data-composition-variables`) so provisional vs final Run A/B/C numbers never require editing motion timelines—and **never fabricate unverified metrics** before `Version #7` completes.
- Strictly pass `npx hyperframes check --snapshots`, `hyperframes-studio` track discipline (`1` graphics track, `1` captions track, `1` video track, `1` audio group), and `/reanimate` frame-by-frame inspection sheets before final MP4 render.

### Non-Goals
- Scaffolding a separate Remotion React TSX pipeline (`Option 2` rejected; `remotion-to-hyperframes` confirms no existing Remotion project exists on disk).
- Generating synthetic stock videos or inventing fake student testimonials, colleges, or accuracy scores.
- Auto-uploading to YouTube or clicking Submit on HackCulture (user handles upload/publish sign-off).

### Anti-Goals
- Hard-cutting muddy overlapping text transitions (`dip/stagger` cleanly instead).
- Running heavy multi-worker headless Chrome locally into OOM on `0.8 GB` available RAM without `--workers 1` or Kaggle GPU offload.
- Committing multi-megabyte `.mp4`/`.webm` renders or raw captures into Git (`git status` stays clean).

---

## 3. Concept & Awwwards Art Direction ("Forensic Split Gazette")

```text
Idea:        Real Indian admissions records, terminal proofs, and live SeatSathi UI collide in an editorial forensic timeline that catches LLM lies in real time.
Metaphor:    An interactive Karnataka exam gazette meets a forensic benchmark oscilloscope — paper columns expose traps; midnight telemetry proves fixes.
Signature:   The Split-Screen Proof Duel + KEA Choice 3 Interception Stamp (unassisted Base fails 0/25 on left ink column while IndicCounsel + RAG locks Verified Green on right).
Emotion:     First 3 seconds feel urgent and unmistakably Indian engineering/admissions-authentic — dense cutoff tables, then crisp surgical clarity.
Motion verb: "Snap like an audit stamp, settle like typeset paper" (Apple/Editorial curve cubic-bezier(0.16, 1, 0.3, 1)).
Screenshot:  Mid-frame showing live SeatSathi voice orb + Hindi/Kannada cards beside structured <tool_call> JSON & green Kaggle pass counters.
```

### Palette (Role-Mapped, AA+ Contrast)
- **`ground-midnight`:** `#060913` (dark telemetry canvas)
- **`ground-gazette`:** `#FAF8F3` (editorial paper contrast scene for KEA bylaw/gazette hooks)
- **`ink-light`:** `#F8FAFC` / muted `#94A3B8`
- **`ink-dark`:** `#0F172A` / hairline `rgba(15, 23, 42, 0.14)`
- **`accent-emerald` (`Verified / Safe / LoRA+RAG`):** `#10B981`
- **`accent-crimson` (`Choice 3 Trap / Base Error 0/25`):** `#EF4444`
- **`accent-cobalt` (`SeatSathi Tool / Worker`):** `#3B82F6`
- **`accent-amber` (`Quant / Warning`):** `#F59E0B`

### Typography (`hyperframes-creative` Offline Contrast + Locally Shipped `@font-face` in `video/assets/fonts/`)
- **Display / Headline Serif:** Pre-bundled `Archivo Black` or locally shipped `Fraunces`/`Playfair Display` (`woff2` `@font-face`) paired with editorial mono for clear typographic hierarchy (avoiding unbundled remote `Plus Jakarta Sans` or pairing two generic sans-serifs).
- **UI Body / Telemetry:** Pre-bundled `Montserrat` (`500`, `700`) + `JetBrains Mono` (`400`, `600`, `tabular-nums` for metric counters and JSON/terminal forensic cards).
- **Regional Indic Verification Scripts:** Locally shipped `@font-face` `.woff2` subsets for `Noto Sans Kannada` + `Noto Sans Devanagari` (guarantees crisp zero-fallback bilingual cards offline).

---

## 4. Technical Architecture & File Map

Everything lives in `video/` (ignored binary outputs/captures in `.gitignore`, checked-in source HTML/CSS/JS/scripts):

```text
video/
├── index.html                  # 95s Finale Walkthrough root (data-duration="95", 1920x1080)
├── brag.html                   # 22s Social Brag Cut root (parameterized data-variable-values / dedicated brag-scene cuts so shorter 3s/8s/7s/4s VO never clips)
├── metrics.json                # Verified metrics store (Adaption + repo tests + Version #6/#7 Kaggle JSON)
├── assets/
│   ├── vendor/gsap.min.js      # Local GSAP 3.12+/3.14 (zero CDN during render)
│   ├── fonts/*.woff2           # @font-face JetBrains Mono, Noto Sans Kannada, Noto Sans Devanagari (+ Display serif/sans)
│   ├── media/                  # Copied/optimized SeatSathi mockups, flow diagrams, tc1..tc6, cropped Adaption shots
│   ├── captures/               # Live Playwright SeatSathi .mp4 (re-encoded h264 yuv420p) + HF/Kaggle/GitHub PNGs
│   └── audio/
│       ├── bgm.mp3             # Reused SeatSathi happy-beats track (ducked cleanly under VO)
│       ├── sfx_whoosh.wav      # Reused/trimmed subtle transition whoosh from ../clipping/assets/sounds/whoosh.wav
│       ├── sfx_stamp.wav       # Deterministically synthesized crisp glass-audit stamp click (-14 LUFS)
│       ├── vo_95s/*.wav        # Per-scene neural voiceover clips + subtitle timing JSON
│       └── vo_22s/*.wav        # Per-scene 22s cutdown voiceover clips
├── compositions/
│   ├── scene-1-hook.html       # (0-12s) Editorial Gazette PDF Scroll + Choice 3 Trap Intercept
│   ├── scene-2-corpus.html     # (12-27s) 37-PDF Forge + BlueprintLinter 11k/11k & 26.6k Corpus Sweep
│   ├── scene-3-adaption.html   # (27-42s) Adaption AutoScientist Bezier Climb (0 -> Grade A 9.0, 73.96% SFT, 71.04% LoRA)
│   ├── scene-4-seatsathi.html  # (42-62s) Live SeatSathi UI Capture + Worker <tool_call> + 9-Language Voice Orb
│   ├── scene-5-duel.html       # (62-77s) Split-Screen Proof Duel (Base vs LoRA + SeatSathi RAG & Version #6/#7 Deltas)
│   ├── scene-6-openhub.html    # (77-88s) Hugging Face + Kaggle T4x2 + GitHub Open-Weights Showcase (Real Screenshots)
│   ├── scene-7-cta.html        # (88-95s) Counter-Wall Proof Summary + SeatSathi / GitHub / HF Lockup
│   └── captions.html           # Single unified captions sub-composition (word-highlight chunks inside 80% Title-Safe)
└── scripts/
    ├── capture_web_assets.py   # Playwright script: captures live seat-sathi.vercel.app video + HF/Kaggle/GitHub PNGs
    ├── generate_vo_and_audio.py# Generates timed edge-tts / Kokoro WAV clips, computes exact scene durations & word timestamps
    ├── build_metrics.py        # Syncs test counts + Kaggle JSON results into video/metrics.json (never invents missing scores)
    └── verify_and_render.ps1   # Runs hyperframes lint/check --snapshots, contact sheets, and low-RAM/GPU render
```

### Mandatory `hyperframes-core` & `hyperframes-studio` Contracts
1. **Standalone Roots (`index.html`, `brag.html`):** Root `<div id="root" data-composition-id="..." data-start="0" data-width="1920" data-height="1080" data-duration="95">`, CSS `width: 100%; height: 100%` (never `1920px`).
2. **Sub-Compositions (`video/compositions/*.html`):** Wrapped in `<template>` (`<style>` and `<script>` inside template), same `id` on host, root, and `window.__timelines[id]`.
3. **Tracks (`hyperframes-studio`):**
   - **Graphics Track (`data-track-index="1"`):** `div` hosts for Scenes 1–7 with `data-composition-src`, `data-start`, `data-duration` sequential without mud overlap; clean transitions + `50/50` split panels inset cleanly inside `80%` Title-Safe margins (`>=192px` L/R, `>=108px` T/B).
   - **Captions Track (`data-track-index="2"`):** Single `captions.html` sub-composition positioned inside `80%` Title-Safe zone (bottom `y >= 880px` clear, centered, dark glass pill).
   - **Video Track (`data-track-index="3"`):** Top-level `<video id="seatsathi-screencast" data-start="42" data-duration="20" src="...">` synced inside Scene 4 frame (**NOT** nested inside another `data-start` HTML wrapper — avoiding `video_nested_in_timed_element`; omit `data-track-kind` on `<video>`/`<audio>` per `hyperframes-studio` schema). Zero `crossorigin` attribute.
   - **Audio Mix (`hyperframes-audio`):** `<audio id="bgm" data-audio-group="music" data-fx-carve='{"enabled":true,"sources":["voiceover"],"strength":0.8}'>`, `<audio id="vo-s1" data-audio-group="voiceover" ...>` .. `<audio id="vo-s7" ...>`, `<audio id="sfx-*" data-audio-group="sfx" ...>` (every tag has unique `id`; ducked via `carve.mjs` or `ffmpeg` loudnorm so speech clarity is broadcast-level!).
4. **Determinism & Lint Compliance:**
   - Pre-computed CSS/GSAP constants (`gsap.fromTo` everywhere; NEVER CSS `transform` paired with GSAP `x`/`y`).
   - Wait for `document.fonts.ready` before building & registering `window.__timelines[id] = tl` (`paused: true`).
   - Zero `Math.random()`, `Date.now()`, `performance.now()`, `<br>` inside body paragraphs, or `autoAlpha`/`visibility` tweens on `.clip`.

---

## 5. Scene-by-Scene Storyboard (`95s` Finale Walkthrough + `22s` Brag Cut)

### Full `95s` Structure (`finale_demo_95s.mp4`)
| Window | Scene (`sub-comp`) | Visuals (Reused + Real Capture) | Motion & Mixed Concept Treatment | Spoken Voiceover Focus (~140 wpm) |
|---|---|---|---|---|
| `0–12s` | **1: Hook — Fatal Choice 3** | Paper-Gazette `#FAF8F3` scrolling real KCET PDF snippets (`assets/media/pdf-strip.png`) + intercepted LLM bug card | **Forensic Intercept:** Crimson stamp slams (`scale 1.4 -> 1.0`, `cubic-bezier(0.16,1,0.3,1)`) over `"Choice 3 keeps your seat"`, snapping to verified KEA rule | *"Indian admissions run across 300-page PDFs and high-stakes KEA traps. One wrong Choice 3 hallucination permanently forfeits a student's allotted seat."* |
| `12–27s` | **2: Forge & Zero-Hallucination Corpus** | Bespoke HTML/SVG 37-PDF-to-JSON architecture diagram (replacing `SeatSathi_System_Flow_Visual.jpg`) + live terminal card (`test_blueprint_audit.py` `11,000/11,000`, `26,625` clean rows, `250`-item held-out bench) | **Gazette Column Sweep:** Left shows 37 official PDFs collapsing into structured JSON rows; green audit badge ticks up to `100.0%` compliance | *"We built IndicCounsel-LLM from 37 official KCET, COMEDK, JoSAA, and NEET bulletins—enforcing zero-hallucination cutoff & bylaw guardrails at 100% pass rate."* |
| `27–42s` | **3: Adaption Data & AutoScientist** | Real Adaption dashboard screenshots (`media_1797075755696_6c2a7187.jpg`, `media_1796796367027_b18fa3f1.png`) + verified SDK telemetry cards (`53e8805f Grade A 9.0`, `d7264e8f 73.96%`, `aa57627d 71.04%` from `docs/MODEL_AND_DATASET_CARDS.md`) + Editorial Reel animated Bezier curve (`0 -> 73.96%`) | **Editorial Reel Morph:** Bezier SVG curve draws smoothly along track grid (`scroll-scrub` motion curve from `notebook799556422b`), revealing Grade A badge | *"On Adaption Labs, we scaled 12,000 contrastive DPO pairs and reasoning traces—reaching a Grade A 9.0 dataset and up to 73.96% AutoScientist win rate on Gemma 4 31B."* |
| `42–62s` | **4: Live SeatSathi + Worker Failover** | **Track 3 real `<video>`** Playwright capture of `seat-sathi.vercel.app` (public `/` + `/rank-predictor`) inside macOS window frame + verified `tc2`/`tc4`/`tc6` app screenshots + `SeatSathi_Voice_Agent.png` + animated 9-language Apple Voice Orb (`brag-output`) + worker `<tool_call>` card | **Continuous World:** Desktop browser window slides smoothly into split layout beside reactive voice orb (English -> Hinglish -> Kannada `ಕನ್ನಡ`) and `<tool_call>` JSON card | *"In production on SeatSathi, client-side cutoff RAG filters 38,151 allotment records locally while a Cloudflare Worker routes structured tool calls across 9 Indian languages."* |
| `62–77s` | **5: Split-Screen Proof Duel** | Dual Gazette-vs-Telemetry Split inside `80%` Title-Safe: Left `#EF4444` Base `Gemma-4-31B` (`0/25` closed-book, `Choice 3` errors) vs Right `#10B981` `IndicCounsel-LoRA + RAG` (initial render uses verified `0/25` Base, `73.96%` SFT, `71.04%` LoRA, `100%` Blueprint `11,000/11,000`, & verified RAG / `Version #6` slot; `metrics.json` hot-patchable once `Version #7` completes) | **Duel Wipe (`data-clip`):** Split divider sweeps left-to-right on audio cue; counters lock final empirical numbers cleanly from `metrics.json` | *"Side by side against base Gemma-4-31B—which fails 0 out of 25 closed-book cutoff checks—IndicCounsel LoRA hits 73.96% AutoScientist SFT win rate, 100% bylaw compliance, and grounded RAG accuracy."* |
| `77–88s` | **6: Open Weights, Datasets & Kaggle** | Staggered 3-card showcase of real Playwright captures: Hugging Face (`LoRA` weights + `7` datasets), Kaggle Dataset (`8.75–10.0` usability), GitHub (`shreeyadav06/IndicCounsel-LLM`) | **Magazine Spread Reveal:** Three crisp browser frames cascade (`stagger: 0.14s`) over dot-matrix Kaggle/HF badges | *"Every dataset, the 250-item held-out benchmark, and complete runnable 4-bit LoRA weights are open-source across Hugging Face, Kaggle, and GitHub."* |
| `88–95s` | **7: Counter-Wall CTA Lockup** | High-tempo metric lockup (`37 PDFs · 38,151 Cutoffs · 9 Languages · Apache 2.0`) + CSS MacBook & iPhone device mockups framing `SeatSathi_Landing_Page.png` & `tc2/tc4/tc6` (replacing `SeatSathi_Gemini_Showcase_Mockup.jpg`) + repo/app URLs | **Editorial Reel Counter Wall:** Metrics snap onto title-safe grid while `seat-sathi.vercel.app` & GitHub lock bottom frame cleanly | *"Try SeatSathi live today or reproduce every benchmark yourself on Kaggle."* |

### Derived `22s` Social Cut (`video/brag.html` -> `brag.mp4` + `brag.jpg` frame-0 poster)
1. **0–3s:** Rapid Choice-3 Intercept Hook (trimmed Scene 1).
2. **3–11s:** Live SeatSathi Playwright clip + 9-language Kannada/Hinglish orb burst (Scene 4 highlight).
3. **11–18s:** Split-Screen Proof Duel counter jump (`0/25 Base -> LoRA + RAG`, Scene 5 highlight).
4. **18–22s:** Metric Lockup + `seat-sathi.vercel.app` & Hugging Face URLs (Scene 7 compressed; best settled frame at ~`20.2s` exported to `brag.jpg` and baked into Frame 0).

---

## 6. Voiceover, Audio Mix & Low-RAM/Kaggle Render Plan

1. **Audio & Narration (`TTS + Music + SFX`):**
   - Generate offline per-scene narration clips using `edge_tts` (`en-IN-NeerjaNeural` / `en-IN-PrabhatNeural`) with local `Kokoro` fallback, measure exact `.wav` durations first (`ffprobe`), **set each scene's `data-duration` = `ceil(vo_duration + 0.8s)` cleanly**, and pass parameterized durations/variables into `brag.html` sub-compositions so compressed `22s` VO never clips.
   - Generate exact phrase-level caption JSON chunks into `captions.html`.
   - Mix `bgm.mp3` (`happy-beats-business-moves-vol-10-by-ende-dot-app.mp3`) carved against `data-audio-group="voiceover"` (`hyperframes-audio` `carve.mjs` or `ffmpeg` sidechain duck `-22 dB` under speech / `-11 dB` gaps) + `whoosh.wav` & `sfx_stamp.wav` below speech (`-18 dB`), normalized cleanly via `ffmpeg` loudnorm (`-14 LUFS`, `-1.5 dBTP`).
2. **QA Gate (`/reanimate` + `hyperframes check`):**
   - Run `npx hyperframes check --snapshots` inside `video/` -> require `0` lint/contrast/overflow/timing errors.
   - Capture stills at **every scene settled point + mid-transitions** into `.reanimate/finale-demo/sheets/`, inspect visually via `read_file` image viewer, fix any clip/collision/text contrast issue.
   - Launch `npx hyperframes preview --background` for quick Studio sign-off before GPU render.
3. **Render Execution Strategy (Protecting Low-RAM Laptop):**
   - **Local Build & Check (`--workers 1`):** Build all scenes, generate VO/BGM mix, run `npx hyperframes check --snapshots` + `.reanimate` contact sheets locally.
   - **Kaggle T4 GPU Offload (`notebook799556422b`):** Package self-contained `video/` bundle into `video_kaggle_bundle.zip` and render full `95s` (`finale_demo_95s.mp4`) + `22s` (`brag.mp4` + `brag.jpg`) with `hyperframes render . --gpu --workers 2` on Kaggle T4 (`30 GB RAM`, `NVENC: True`), preserving low-RAM laptop stability.

---

## 7. Left to Builder (`writing-plans` -> `executing-plans`)

- Exact `video/scripts/capture_web_assets.py` selectors and wait triggers for `seat-sathi.vercel.app`, HF, Kaggle, and GitHub screenshots + privacy crop coordinates for Adaption Cloud `media_*` screenshots.
- Exact `video/scripts/generate_vo_and_audio.py` voice selection, phrase timing generation, and `ffmpeg` loudness/ducking filtergraph.
- Individual HTML/CSS/GSAP implementation of `scene-1` through `scene-7`, `captions.html`, `index.html`, and `brag.html` following `hyperframes-core` and `hyperframes-animation` lint-clean patterns.
- `video/metrics.json` ships initially with verified repo metrics (`0/25` Base closed-book, `73.96%` AutoScientist SFT win rate, `71.04%` LoRA win rate, `11,000/11,000` `100%` Blueprint compliance, `26,625` clean rows, `38,151` cutoffs) and cleanly supports a 1-command `patch_version7.py` + fast Kaggle re-render once `Version #7` completes.

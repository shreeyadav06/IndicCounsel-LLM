# IndicCounsel-LLM: Full Master Implementation Plan
*Adaptive Intelligence Challenge (Adaption Labs & HackCulture)*

Refer to the complete technical plan:
- Canonical plan artifact: `indic_counsel_llm_plan.md`
- Master research dossier: `AI_Brain/research_notes.md`

## Architecture Summary
`IndicCounsel-LLM` is a sovereign multimodal & agentic admission intelligence system for Indian entrance exams (KCET, COMEDK, JEE, NEET).
- **Multimodal In**: Voice stream (WebRTC), Silent text chat (Library Mode), Rank card image upload (OCR).
- **Multimodal Out**: Audio voice synthesis, React recommendation cards (`[E001-E200]`), Dynamic cutoff trend charts, Downloadable option-entry PDF.
- **Agentic Tools**: `tool_web_search` (KEA announcements), `tool_cutoff_db` (deterministic historical SQL/IndexedDB), `tool_scorecard_ocr` (vision rank extraction), `tool_option_generator` (KEA Choice 1-4 logic).
- **Multilingual**: Kannada, Hindi, Tamil, Telugu, Marathi, Malayalam, Bengali, English.
- **Adaption Stack**: `Gemma 4 26B A4B Instruct` (Multimodal) + `DeepSeek V4 Flash`, `Forge`, `Blueprint`, `Expand`, `AutoScientist`, `Visualize`.
- **Target**: Open weights on Hugging Face & Kaggle + `IndicCounsel-Bench` verification (>90% accuracy vs <35% baseline).


# AGENTS.md: Mandatory Rules & Execution Guardrails
*Project: IndicCounsel-LLM (Adaptive Intelligence Challenge)*

All agents, subagents, and automated workflows operating in this repository MUST strictly follow these rules before creating, editing, or pushing any code.

---

## 1. Automated Checklist & Progress Rule (MANDATORY)
- **User Approval Gate**: Never mark any task `[x]` in `WEEKLY_PROGRESS_CHECKLIST.md` without explicit user approval in chat (`Approved`, `Proceed`, `Looks good`, etc.).
- **Automatic Execution on Approval**: Once approved by the user:
  1. Immediately edit `WEEKLY_PROGRESS_CHECKLIST.md` and flip the corresponding `[ ]` to `[x]`.
  2. Update the Live Progress Dashboard table (credits spent, tokens utilized, status).
  3. Log the update in `AI_Brain/research_notes.md`.
  4. Automatically commit and push to GitHub `origin main`:
     ```bash
     git add WEEKLY_PROGRESS_CHECKLIST.md AI_Brain/
     git commit -m "chore(progress): [x] auto-checked <task-name> upon user approval"
     git push origin main
     ```

---

## 2. Pre-Flight Checks Before Writing Code
- **Consult Ponytail Ladder**:
  1. YAGNI: Only write code that directly solves the current approved task.
  2. Reuse First: Maximize code reuse from the SeatSathi folder (`seatsathi github upload`), including PDF extraction coordinate scripts and React/LiveKit voice components.
  3. Standard Library / Native Features: Avoid adding unnecessary third-party dependencies.
- **Consult VibeSec Security Principles**:
  - Never hardcode API keys or secrets in client bundles (`VITE_*`).
  - Keep all backend endpoints authenticated and rate-limited.

---

## 3. Pre-Flight Checks Before Pushing to Git
Before running `git push origin main`:
1. **Working Tree Check**: Run `git status` to ensure untracked artifacts or unwanted cache files (`__pycache__`, `node_modules`, `.env`) are ignored by `.gitignore`.
2. **Conventional Commit Messages**: Follow conventional commits strictly:
   - `feat:` for new capabilities or pipeline stages
   - `docs:` for plans, checklists, and AI Brain notes
   - `chore:` for housekeeping, progress tracking, and config
   - `test:` for benchmark harnesses and eval runs
3. **Verify Remote Sync**: Ensure local branch is fast-forwarded and in sync with `origin main`.

---

## 4. Adaption Platform & Token Economics Guardrails
- **Weekly Token Budgets**:
  - **Week 1 (Nov 23 - Nov 28)**: 250 credits max (~1.78B tokens via `DeepSeek V4 Flash` on Forge/Expand).
  - **Week 2 (Nov 29 - Dec 05)**: 350 credits max (~1.35B tokens via `Gemma 4 26B` on AutoScientist).
  - **Week 3 (Dec 06 - Dec 12)**: 350 credits max (~1.35B tokens on IndicCounsel-Bench).
  - **Buffer (Dec 13 - Dec 17)**: 50 credits for final demo tuning.
- **Never exhaust credits early**: Always track credit consumption before and after launching large synthetic expansion or training jobs.

---

## 5. Verification Before Claiming Done
- **Evidence Over Assertion**: Never declare a feature, benchmark, or model training complete without providing empirical proof (command output, loss metrics, benchmark accuracy percentages, or visual verification).

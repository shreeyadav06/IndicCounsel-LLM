"""Generate 3,000 pure 9-language Voice, OCR & SeatSathi tool rows (Track B production & localization seed)."""

import json
import os
import sys

sys.path.insert(0, os.path.abspath("."))
from blueprint.policy_linter import BlueprintPolicyLinter
from scripts.build_master_v2_seeds import (
    CATEGORY_LABELS,
    chance_band,
    meta_snippet,
    predict_kcet,
)
from scripts.build_v3_elite_and_dpo import LANG_CONFIGS, load_real_records

OUT_PATH = "data/forge/v3_voice_9lang_3000.jsonl"

NATIVE_INTROS = {
    "en": ("Hello! I am SeatSathi, your admission advisor.", "Should I filter additional Safe options or check KEA option-entry fees?"),
    "hinglish": LANG_CONFIGS[0][1:],
    "hi": LANG_CONFIGS[1][1:],
    "kn": LANG_CONFIGS[2][1:],
    "ta": LANG_CONFIGS[3][1:],
    "te": LANG_CONFIGS[4][1:],
    "mr": LANG_CONFIGS[5][1:],
    "bn": LANG_CONFIGS[6][1:],
    "ml": LANG_CONFIGS[7][1:],
}

NATIVE_QUERY_TEMPLATES = {
    "en": "[VOICE_CALL] Hi SeatSathi, my KCET rank is {rk:,} under {cat} with {pcm}/300 PCM. Check {name} ({code}) {br} per official {yr} {rnd} cutoffs.",
    "hinglish": "[VOICE_CALL] SeatSathi please check karo: KCET rank {rk:,} ({cat}), PCM {pcm}/300. Kya {yr} {rnd} me {name} ({code}) ka {br} milega?",
    "hi": "[VOICE_CALL] सीटसाथी कृपया बताएं: मेरी KCET रैंक {rk:,} ({cat}) और PCM अंक {pcm}/300 हैं। आधिकारिक {yr} {rnd} में {name} ({code}) का {br} कैसा विकल्प है?",
    "kn": "[VOICE_CALL] ಸೀಟ್‌ಸಾಥಿ ದಯವಿಟ್ಟು ಪರಿಶೀಲಿಸಿ: ನನ್ನ KCET ರ್ಯಾಂಕ್ {rk:,} ({cat}), PCM {pcm}/300. ಅಧಿಕೃತ {yr} {rnd} ಕಟ್‌ಆಫ್ ಪ್ರಕಾರ {name} ({code}) {br} ಸಿಗಬಹುದೇ?",
    "ta": "[VOICE_CALL] சீட்‌சாதி தயவுசெய்து சரிபார்க்கவும்: எனது KCET தரவரிசை {rk:,} ({cat}), PCM {pcm}/300. அதிகாரப்பூர்வ {yr} {rnd} படி {name} ({code}) {br} கிடைக்குமா?",
    "te": "[VOICE_CALL] సీట్‌సాథీ దయచేసి చూడండి: నా KCET ర్యాంక్ {rk:,} ({cat}), PCM {pcm}/300. అధికారిక {yr} {rnd} కటాఫ్ ప్రకారం {name} ({code}) {br} వస్తుందా?",
    "mr": "[VOICE_CALL] सीटसाथी कृपया तपासा: माझी KCET रँक {rk:,} ({cat}), PCM {pcm}/300 आहे. अधिकृत {yr} {rnd} नुसार {name} ({code}) {br} मिळू शकेल का?",
    "bn": "[VOICE_CALL] সিটসাথী দয়া করে দেখুন: আমার KCET র‍্যাঙ্ক {rk:,} ({cat}), PCM {pcm}/300। অফিসিয়াল {yr} {rnd} অনুযায়ী {name} ({code})-এ {br} পাওয়া যাবে কি?",
    "ml": "[VOICE_CALL] സീറ്റ്‌സാത്തി ദയവായി പരിശോധിക്കൂ: എന്റെ KCET റാങ്ക് {rk:,} ({cat}), PCM {pcm}/300. ഔദ്യോഗിക {yr} {rnd} പ്രകാരം {name} ({code})-ൽ {br} ലഭിക്കുമോ?",
}


def _load_blocked_prompts() -> set[str]:
    blocked = set()
    for p in (
        "data/forge/v3_indic_counsel_sft_1500.jsonl",
        "data/forge/v3_dpo_12k_seat_sathi.jsonl",
        "benchmarks/indic_counsel_bench_250.jsonl",
    ):
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        r = json.loads(line)
                        txt = (r.get("instruction") or r.get("prompt") or "").strip().lower()
                        blocked.add(" ".join(txt.split()))
    return blocked


def generate_voice_scale(target: int = 3000) -> list[dict]:
    kc_recs, cm_recs, meta_map = load_real_records()
    blocked = _load_blocked_prompts()
    linter = BlueprintPolicyLinter()
    langs = list(NATIVE_INTROS.keys())

    rows, seen = [], set()
    idx = 0
    while len(rows) < target:
        lang = langs[len(rows) % len(langs)]
        greet, outro = NATIVE_INTROS[lang]
        scenario = len(rows) % 3

        if scenario == 0:
            code, name, br, yr, rnd, cat, cut = kc_recs[(idx * 3 + 11) % len(kc_recs)]
            pcm = 172 + ((idx * 13) % 126)
            kc_s = 69 + ((idx * 9) % 109)
            merit, puc_p, kc_p, est, _, _ = predict_kcet(pcm, kc_s)
            rk = max(65, int(cut * [0.76, 0.95, 1.07, 1.21][idx % 4]) + ((idx * 19) % 37))
            band = chance_band(rk, cut)
            cat_desc = CATEGORY_LABELS.get(cat, f"{cat} quota")
            meta = meta_snippet(meta_map, code, name)
            instr = NATIVE_QUERY_TEMPLATES[lang].format(rk=rk, cat=cat, pcm=pcm, name=name, code=code, br=br, yr=yr, rnd=rnd)
            resp = (
                f"{greet}\n\n"
                f"**1. Ground-Truth {yr} {rnd} Cutoff ({name}, `{code}`):**\n"
                f"Official KEA records for **{br}** under **{cat} ({cat_desc})** show a closing rank of **{cut:,}**. "
                f"With KCET rank **{rk:,}** (`margin = {cut - rk:+,}`), this choice falls in the **{band}** zone (`Safe >= +1,200`, `Moderate -800..+1,199`, `Reach < -800`). "
                f"Cross-checking your `{pcm}/300` PCM (`{puc_p}%`) and `{kc_s}/180` KCET (`{kc_p}%`) produces a 50:50 composite index of **{merit}%** (`~{est:,}` model baseline).\n\n"
                f"**2. Placements, Fees & Legal Terms:**\n"
                f"{meta} Hold your original **Verification Slip**, confidential **Secret Key**, and review **Mock Allotment** before locking **Choice 1** (freeze) or **Choice 2** (hold upward upgrade). "
                f"Check **Supernumerary Quota (SNQ)** 5% waiver eligibility (`<= INR 8 LPA`).\n\n"
                f"{outro}"
            )
            ttype = "voice_cutoff_and_merit"

        elif scenario == 1:
            code, name, br, yr, rnd, cat, cut = cm_recs[(idx * 5 + 7) % len(cm_recs)]
            rk = max(95, int(cut * [0.81, 0.98, 1.14][idx % 3]) + ((idx * 23) % 41))
            clean_code = code.replace("COMEDK_", "")
            meta = meta_snippet(meta_map, clean_code, name)
            fname = f"voice_ocr_{lang}_{yr}_{idx}.pdf"
            args = {"fileName": fname}
            rec_args = {"rank": rk, "category": cat, "course": br, "examType": "COMEDK"}
            instr = f"[SCORECARD_VOICE:{lang}] Document `{fname}` uploaded (COMEDK {yr} {rnd}, rank {rk:,}, {cat}). Extract scorecard details and refresh recommendation cards for {name} ({code}) {br}."
            resp = (
                f"{greet}\n\n"
                f"### Scorecard OCR & Card Sync Protocol\n"
                f"Per SeatSathi's Zero-Hallucination Policy, uploaded rank cards and live recommendation updates are routed through verified `toolsDeclaration` calls before quoting closing numbers:\n"
                f"<tool_call>{json.dumps({'name': 'extract_pdf_data', 'arguments': args}, ensure_ascii=False)}</tool_call>\n"
                f"<tool_call>{json.dumps({'name': 'get_college_recommendations', 'arguments': rec_args}, ensure_ascii=False)}</tool_call>\n\n"
                f"**Official Benchmark Summary ({name} — {br}):** Verified COMEDK **{yr} {rnd}** (`{cat}`) closed at **{cut:,}** (`diff = {cut - rk:+,}` -> **{chance_band(rk, cut)}**). "
                f"{meta} Verify your **Verification Slip**, **Mock Allotment**, **Secret Key**, and **Choice 2** fee schedule before locking Round 2.\n\n{outro}"
            )
            ttype = "voice_scorecard_ocr_tool"

        else:
            code, name, br, yr, rnd, _, cut = kc_recs[(idx * 7 + 29) % len(kc_recs)]
            rk = max(140, int(cut * 0.91) + ((idx * 31) % 47))
            q_pair = [("2AG", "2AR"), ("GM", "GMR"), ("3BG", "3BK"), ("1G", "KKR")][idx % 4]
            args = {"collegeName": name, "category": q_pair[0], "course": br, "examType": "KCET"}
            instr = f"[QUOTA_VOICE:{lang}] Rank {rk:,}, certificate category {q_pair[0]} at {name} ({code}) {br} ({yr} {rnd}). Check cutoff tool and tell me if {q_pair[1]} seats can be claimed."
            resp = (
                f"{greet}\n\n"
                f"**Quota Boundary Check (`{q_pair[0]}` vs `{q_pair[1]}`):**\n"
                f"No. KEA strictly segregates `{q_pair[0]}` from `{q_pair[1]}` (`K` Kannada Medium, `R` Rural, `KKR/HKR` Article 371J). "
                f"Never enter `{q_pair[1]}` options without valid original RD/study certificates verified on your **Verification Slip**.\n\n"
                f"### Verified Lookup\n"
                f"<tool_call>{json.dumps({'name': 'get_specific_college_cutoff', 'arguments': args}, ensure_ascii=False)}</tool_call>\n\n"
                f"Benchmarking `{name} ({code})` {br} official **{yr} {rnd}** cutoff (**{cut:,}**), confirm **Mock Allotment**, **Secret Key**, and use **Choice 2** (never Choice 3) if holding a seat for upgrade or applying for **Supernumerary Quota** (`SNQ`).\n\n{outro}"
            )
            ttype = "voice_quota_tool_guard"

        idx += 1
        norm = " ".join(instr.strip().lower().split())
        if norm in blocked or norm in seen:
            continue
        audit = linter.audit_record({"instruction": instr, "response": resp, "metadata": {}})
        assert audit["passed"], f"Blueprint violation in voice scale idx={idx}: {audit['violations']}"
        seen.add(norm)
        rows.append({"instruction": instr, "response": resp, "exam": "SEATSATHI_VOICE_9LANG", "task_type": ttype, "language": lang})
    return rows


def main():
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    rows = generate_voice_scale(3000)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    mb = os.path.getsize(OUT_PATH) / (1024 * 1024)
    print(f"Wrote {len(rows):,} 9-lang voice rows -> {OUT_PATH} ({mb:.2f} MB)")


if __name__ == "__main__":
    main()

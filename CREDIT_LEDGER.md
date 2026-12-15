# Adaption Ledger

> **Audit Note:** Every figure below is traced directly from uploaded screenshots (`media_*`) and session logs. Exact observed values have no prefix; user-rounded items keep `~`.
> **Billing Reference:** Verify itemized Dec 1–31 usage anytime under Adaption -> **Profile & Settings -> Payment details -> See breakdown**.

---

## Live Wallet Snapshot (As of Dec 10, 2026 — 23:38 IST)

| Metric | Amount | Exact Breakdown |
|---|---:|---|
| **Week 2 Cumulative Usage (Main Metric)** | **~12,117** | **`11,617` exact** + `~500` est. launched across Batches 1–9 |
| **Adaption Billing Meter (`Dec 1–31`)** | **$14,172.01** | Observed at **`23:38 IST (11:38 PM 10-Dec-26)`** (`$13,442.01 + $730.00` settled, `media_1796926111364_7579b22e.jpg`) |
| **Current Available Balance** | **6,149.994** | `1,399.994 + 4,750` (friend referral signups observed at `23:38 IST`) |
| **Batch 1 — Dec 03 Evening (By 22:15 IST)** | **2,477** | `108` (AutoScientist Gemma 4) + `1,090` (`indic_counsel_seed`) + `1,279` (`indic_counseling_knowledge_base`) |
| **Batch 2 — Dec 04 Midnight (00:25–00:50 IST)** | **~2,095** | `508` + `487` + `~500` (user stated) + `600` (AutoScientist) |
| **Batch 3 — Dec 04 Afternoon (14:45–15:02 IST)** | **2,345** | Exact delta (`7,246 - 4,901`) across 4 `v2` SeatSathi `Expand` runs |
| **Batch 4 — Dec 04 Afternoon (15:18 IST)** | **900** | `AutoScientist` on `india_college_admission_qa` (`400 Domain + 500 Diversity + 0 GPU`) |
| **Batch 5 — Dec 04 Night (22:25 IST)** | **900** | `AutoScientist` (`Gemma 4 31B Instruct`) on `v2_agentic_multimodal_master_500.jsonl` (`400+500+0` GPU) |
| **Batch 6 — Dec 04 Night (22:28 IST)** | **900** | `AutoScientist` (`8x H100`) on `v2_kcet_master_500.jsonl` (`400+500+0` GPU) |
| **Batch 7 — Dec 04 Night (22:33 IST)** | **700** | `AutoScientist` (`1x H100`) on old augmented dataset (`400 Domain + 300 Diversity + 0 GPU`) |
| **Batch 8 — Dec 04 Night (22:59 IST)** | **900** | `AutoScientist` (`Qwen3.6 35B A3B`, `2x H100`) on `v2_jee_josaa_master_500.jsonl` (`400+500+0` GPU) |
| **Batch 9 — Dec 05 Morning (11:15 IST)** | **900** | `AutoScientist` (`Qwen/Qwen3.6-27B`, full SFT) on `v2_neet_comedk_master_500.jsonl` (`400+500+0` GPU) |
| **Live Snapshot (Dec 13, 2026 — 16:40 IST)** | — | — |
| **Adaption Billing Meter (`Dec 1–13`)** | **$16,437.01** | Verified (`media_1797160239796_af4dd58a.jpg`): `$6,248.01` settled since Week 2 (`$10,189.00`) |
| **Account Balance Before Dec 13 Lockout** | **4,649.994** | Verified (`media_1797160239796_af4dd58a.jpg`) prior to accidental Dec 13 account flag |

---

## Verified Chronological Ledger

### Week 1 Baseline (Nov 26 – Nov 28, 2026)
| Date / Time (IST) | Event | Added (+) | Used (-) | Balance After | Evidence |
|---|---|---:|---:|---:|---|
| Nov 26–27 | Initial Adaption setup & baseline runs | +1,000+ | — | 1,587 | `2026-11-27 15:42Z` note (`1,587`) |

> # TOTAL CREDITS USED — WEEK 1 (ENDED SATURDAY NOV 28, 6:00 PM IST): VERIFY IN `Payment details -> See breakdown` (Ending Balance Observed: `1,587 Credits`)

---

### Week 2 — Batch 1 (Dec 03 Evening) — **Exact Total: `2,477`**
| Date / Time (IST) | Event / Dataset | Added (+) | Used (-) | Balance After | Evidence |
|---|---|---:|---:|---:|---|
| Dec 03, 21:32 | Friend signups before Week 2 push | +750 | — | 2,337 | Session message `2026-12-03T16:02Z` |
| Dec 03, 21:48 | Referral added (`+250`) | +250 | — | **2,587** | Session message `2026-12-03T16:18Z` |
| Dec 03, 21:51 | `Gemma 4 (31B Instruct)` AutoScientist (`indic_counsel_seed`, `0` H100 GPU) | — | **108** | **2,479** | Session step `642` + Payment details (`$108.00`) |
| Dec 03, 22:05 | `Expand` on `indic_counsel_seed` (`15,311 -> 124,215` rows) | — | **1,090** | **1,389** | `media_1796315733226_3208ce5a.jpg` |
| Dec 03, 22:10 | `Expand + Localize` on `indic_counseling_knowledge_base` (`136,847` rows) | — | **1,279** | **110** | Session step `666` |
| Dec 03, by 22:42 | +2 referrals arrived (`110 + 500 = 610`) | **+500** | — | **610** | `media_1796317890182_166befe7.png` |

### Week 2 — Batch 2 (Dec 04 Midnight) — **`~2,095` (`1,595` exact + `~500` est.)**
| Date / Time (IST) | Event / Dataset | Added (+) | Used (-) | Balance After | Evidence |
|---|---|---:|---:|---:|---|
| Dec 03–04 night | Friend signups (`+250` each -> `+4,000`) | **+4,000** | — | **4,610** | `media_1796324087942_e4bc7e31.jpg` |
| Dec 04, 00:25 | Overnight Dataset #1 (`48,000 rows`) | — | **508** | **4,102** | `media_1796324087942_e4bc7e31.jpg` |
| Dec 04, 00:33 | Overnight Dataset #2 (`45,500 rows`) | — | **487** | 3,615 | `media_1796324613849_de47bc59.jpg` |
| Dec 04, 00:38 | Overnight Dataset #3 | — | **~500** | ~3,115 | Session message `2026-12-03T19:08Z` |
| Dec 04, 00:50 | AutoScientist (`400 Domain + 200 Diversity + 0 GPU`) | — | **600** | **~2,400–2,515** | `media_1796325628481_e2297c5c.jpg` + user report |

### Week 2 — Batch 3 & 4 (Dec 04 Afternoon) — **Exact Total: `3,245`**
| Date / Time (IST) | Event / Dataset | Added (+) | Used (-) | Balance After | Evidence |
|---|---|---:|---:|---:|---|
| Dec 04, overnight–14:16 | Additional friend referrals before afternoon build | **~+4,846** | — | **7,246** | `media_1796373997672_90a00b61.png` (`2:16 PM`) |
| Dec 04, 14:45–15:02 | 4x `v2` SeatSathi `Expand` (`44.5k` rows each; #1 = `440`, #2–4 = `1,905`) | — | **2,345** | **4,901** | `media_1796375747324_2dbc08f0.jpg` + `media_1796376725610_b124dc4e.png` |
| Dec 04, 15:18 | `AutoScientist` on `india_college_admission_qa` (`400 Domain + 500 Diversity + 0 GPU`) | — | **900** | **4,001** | `media_1796377690955_dab97e9c.png` + `media_1796377690955_d31e1bda.png` |
| Dec 04, 20:40 | +2 friend referrals (`+500`) + `+4` residual job credit adjustment (`$5,672.00` billing meter) | **+504** | — | **4,505** | `media_1796397112964_ac870243.png` (`Payment details`) |
| Dec 04, 22:25 | `AutoScientist` (`Gemma 4 31B`) on `v2_agentic_multimodal_master_500.jsonl` (`60,951` rows; `400+500+0` GPU) | — | **900** | **3,605** | `media_1796403333996_337beb6c.jpg` |
| Dec 04, 22:28 | `AutoScientist` (`8x H100`) on `v2_kcet_master_500.jsonl` (`53,405` rows; `400+500+0` GPU) | — | **900** | **2,705** | `media_1796403511445_87950b9c.jpg` |
| Dec 04, 22:33 | `AutoScientist` (`1x H100`) on old augmented dataset (`400 Domain + 300 Diversity + 0 GPU`) | — | **700** | **2,005** | `media_1796403820485_8a5ff5cd.jpg` (`10:33 PM 04-Dec-26`) |
| Dec 04, 22:59 | `AutoScientist` (`Qwen3.6 35B A3B`, `2x H100`) on `v2_jee_josaa_master_500.jsonl` (`400+500+0` GPU) | — | **900** | **1,105** | `media_1796405401815_509be361.jpg` (`10:59 PM 04-Dec-26`) |
| Dec 04, 23:02 | +1 friend referral (`+250`, `$5,792.00` settled billing meter) | **+250** | — | **1,355** | `media_1796405530129_92bcb16b.png` (`11:02 PM 04-Dec-26`) |
| Dec 05, by 11:13 | Friend referrals + balance adjustment overnight (`1,355 -> 2,472`) | **+1,117** | — | **2,472** | `media_1796453323765_80092a21.jpg` (`11:13 AM 05-Dec-26`) |
| Dec 05, 11:15 | `AutoScientist` (`Qwen/Qwen3.6-27B`, full SFT, 3 epochs) on `v2_neet_comedk_master_500.jsonl` (`400+500+0` GPU) | — | **900** | **1,572** | `media_1796453313899_0f71060e.png` + `media_1796453318744_957df447.png` |
| Dec 05, 11:17–12:19 | Official billing meter settled up to `$9,115.00` (`1,572` balance confirmed) | — | — | **1,572** | `media_1796453309431_0450ae15.jpg` + `media_1796453398675_f431ed75.png` |
| Dec 05, 13:01 | Billing meter climbed `+$839.00` to **`$9,954.00`** + `+61` settlement adjustment | **+61** | — | **1,633** | `media_1796455895292_140fa891.png` (`1:01 PM 05-Dec-26`) |
| Dec 05, 14:55 | `Improve Data Quality` (`v3_indic_counsel_sft_1500`, `1,500` rows, `Extensive` + `Blueprint`) | — | **15** | **1,618** | `media_1796462665971_6a213ae1.png` + `29 min` est. |
| Dec 05, 15:05 | `Improve Data Quality -> Preference pairs` (`v3_dpo_12k_seat_sathi`, `12,000` rows) | — | **120** | **1,498** | `media_1796463343966_b4ceaec5.png` (`3:05 PM 05-Dec-26`) |
| Dec 05, 15:51 | `+2` friend referrals arrived (`+250` each -> `+500`) | **+500** | — | **1,998** | `media_1796466162752_c7f90c45.png` (`3:51 PM 05-Dec-26`) |
| Dec 05, 16:46 | `+1` friend referral (`+250`) + `$9,969.00` settled (`+$15` `v3` SFT adapt) | **+250** | — | **2,248** | `media_1796469389292_0de15ae7.jpg` (`4:46 PM 05-Dec-26`) |
| Dec 05, 16:46 | `AutoScientist` SFT (`google/gemma-4-31B-it`, `Full`, `12K+10K`) on `v3_indic_counsel_sft_1500` (`d7264e8f`) | — | **220** | **2,028** | `media_1796469409158_aecce8f0.jpg` + SDK `d7264e8f-99f2-4b6c-a3ac-d467e488cce2` |
| Dec 05, 17:28 | Billing meter crossed **`$10,189.00`** (`+$220.00` `d7264e8f` settled) | — | — | **2,028** | `media_1796471941944_e65ab192.png` (`5:28 PM 05-Dec-26`) |

> # TOTAL CREDITS USED — WEEK 2 (ENDS SATURDAY DEC 05, 6:00 PM IST): **`~12,472+ CREDITS` LAUNCHED** (`$10,189.00` SETTLED ON METER @ `17:28 IST`) | BALANCE: **`2,028 CREDITS`**

*(All 4 `v2` AutoScientist jobs are now in flight before Saturday Dec 05, 6:00 PM IST! Click **`See breakdown`** on `Payment details` if reconciling settled vs running jobs.)*

---

## Week 2 AutoScientist Run Queue (Latest Dashboard Status)

| # | Status | Target Job / Model | Dataset | Allocation | Notes |
|---:|:---:|---|---|---:|---|
| 1 | `[x]` Success (**+50.3%**) | `AutoScientist` | `india_college_admission_qa` | **900** | Launched Dec 04, 15:18 IST (`4,901 -> 4,001`) |
| 2 | `[x]` Success (**59.4%**) | `AutoScientist` (`Gemma 4 31B Instruct`) | `v2_agentic_multimodal_master_500.jsonl` (`60,951` rows) | **900** | Launched Dec 04, 22:25 IST (`c3056f22`, `3/3` iters) |
| 3 | `[x]` Success (**41.3%**) | `AutoScientist` (`Qwen/Qwen3.5-122B-A10B`) | `v2_kcet_master_500.jsonl` (`53,405` rows) | **900** | Launched Dec 04, 22:28 IST (`52818171`, `3/3` iters) |
| 4 | `[x]` Success (**44.2%**) | `AutoScientist` (`Qwen3.6 35B A3B`, `2x H100`) | `v2_jee_josaa_master_500.jsonl` | **900** | Launched Dec 04, 22:59 IST (`4b05368d`, `3/3` iters) |
| 5 | `[x]` Success (**45.2%**) | `AutoScientist` (`Qwen/Qwen3.6-27B`, full SFT) | `v2_neet_comedk_master_500.jsonl` | **900** | Launched Dec 05, 11:15 IST (`f1d07bbe`, `3/3` iters) |
| 6 | `[x]` Success (**74.0%**) | `AutoScientist` (`google/gemma-4-31B-it`, `Full`) | `v3_indic_counsel_sft_1500` (`42947cec`) | **220** | Launched Dec 05, 16:46 IST (`d7264e8f`, `4/4` iters) |

---

## Week 3 Ledger (Dec 06 – Dec 12, 2026 | Ends Saturday Dec 12, 6:00 PM IST)
| Date / Time (IST) | Event / Dataset | Added (+) | Used (-) | Balance After | Evidence |
|---|---|---:|---:|---:|---|
| Dec 05, 23:00 | Friend referral signups (`+3,750`) | **+3,750** | — | **5,778** | `media_1796491855774_2fd3b5e6.png` |
| Dec 06, 09:09 | Billing meter settled **`$10,309.00`** (`+$120.00` `d42c50d1` settled) | — | — | **5,778** | `media_1796528374566_049ed528.png` |
| Dec 06, 09:12 | `AutoScientist` DPO (`8c41e1cd`, `google/gemma-4-31B-it`, `Full`, `alignment`, `12K+10K`) on `v3_dpo_12k_seat_sathi` | — | **220** | **5,558** | SDK `8c41e1cd-6391-45c0-9550-3ce32481a923` |
| Dec 06, 09:16 | `datasets.adapt` (`31c96c53`, `v3_voice_9lang_3000`, `9` Indic langs + `10K` expand, `Blueprint`) | — | **370** | **5,188** | `media_1796528888153_f7510505.png` + SDK `31c96c53` |
| Dec 06, 09:28 | `IndicCounsel-Bench-250` 25-item baseline (`gemma-4-31b-it` -> `0/25 = 0.0%`) | — | **0.006** | **5,187.994** | `scripts/eval_indic_bench.py` |
| Dec 06, 09:30 | `AutoScientist` Reasoning SFT (`812b165a`, `google/gemma-4-31B-it`, `Full`, `12K+10K`) on `v3_reasoning_sft_2500_raw` (`33be04b6`) | — | **220** | **4,967.994** | `media_1796531421479_c19e7677.png` + SDK `812b165a` |
| Dec 06, 18:41 | `datasets.adapt` (`a2b552c2`, `v4_elite_5000_sft`, `5,000` English/Hinglish rows, `reasoning_traces + extensive + Blueprint`) | — | **49** | **4,918.994** | `media_1796564974186_c29fa754.png` + SDK `a2b552c2` (`succeeded`, `+2.9%`) |
| Dec 07, 09:43 | `AutoScientist` `Full SFT` (`e9d5bae6`, `google/gemma-4-31B-it`, `15K+12K`, `5` iters) on `v4_elite_5000_sft` (`a2b552c2`) | — | **270** | **4,648.994** | `media_1796616842284_520b6616.png` + SDK `e9d5bae6` |
| Dec 08, 20:12 | `datasets.adapt` (`9ca9f4d5`, `v5_apex_1500_sft`, `1,500` rows, `hallucination_mitigation=False`, `+11.7%` / `+87%` completion) | — | **14** | **4,634.994** | SDK `9ca9f4d5` (`succeeded`) + `media_1796748062725_395275f8.png` |
| Dec 08, 20:13 | `datasets.invent` (`fd0aef5b`, `indic_counsel_invent_5000`, `academic_education.college_admissions`, `5,000` rows) | — | **500** | **4,134.994** | SDK `fd0aef5b-c292-434f-b5a9-cd24fa8aa59d` |
| Dec 08, 22:12 | `AutoScientist` `LoRA` (`aa57627d`, `google/gemma-4-31B-it`, `15K+12K`, `5` iters) on `v5_apex_1500_sft` (`9ca9f4d5`) | — | **270** | **3,864.994** | `media_1796749975541_9fb91244.png` + SDK `aa57627d` (`71.04%`, pushed to HF) |
| Dec 09, 11:36 | Billing meter settled **`$12,222.01`** (`+$770.00`: `fd0aef5b` `500` + `aa57627d` `270`) | — | — | **3,864.994** | `media_1796796415772_ee0f50ec.png` |
| Dec 09, 12:00 | `AutoScientist` `Full SFT` (`ee615f0e`, `google/gemma-4-31B-it`, `15K+12K`, `5` iters) on `indic_counsel_invent_5000` (`score 8.4`) | — | **270** | **3,594.994** | `media_1796798140492_5d0cbf8e.png` + `$12,492.01` settled |
| Dec 09, 12:05 | `AutoScientist` `WarmStart` DPO (`a2f2c626`) failed during HF checkpoint setup (`$0` billed) | — | **0** | **3,594.994** | SDK `a2f2c626` (`failed`, unbilled) |
| Dec 09, 13:29 | Billing meter settled **`$12,492.01`** (`+$270.00` `ee615f0e`); UI Retry `76d3e70b` (`Nemotron-120B`, `28.07%`) | — | **0** | **3,594.994** | `media_1796803212142_6ab59e8e.png` + SDK `76d3e70b` |
| Dec 10, 19:53 | `AutoScientist` `WarmStart` DPO (`505e8781` & `72103b37`) failed at `0.0` iters (`$0` billed, Gemma-4 LoRA infra bug) | — | **0** | **3,594.994** | Email confirmed by Andrija (`adaptionlabs.ai`) |
| Dec 10, 19:53 | `datasets.invent` (`0dfff4fc`, `indic_counsel_invent_testing_5000`, `5,000` rows) | — | **500** | **3,094.994** | SDK `0dfff4fc` (`succeeded`, `score 8.4`) |
| Dec 10, 19:56 | `AutoScientist` `Full SFT` (`b09b86e4`, `google/gemma-4-31B-it`, `20K+15K`, `5` iters) on `v5_apex_1500_sft` (`9ca9f4d5`) | — | **350** | **2,744.994** | `media_1796913546994_e3acc6c3.jpg` + SDK `b09b86e4` |
| Dec 10, 22:22 | `datasets.combine` (`18a8a27a`, `indic_counsel_apex_combined_13k`: `v3` + `v5` + both `Invent`, `13,000` rows) | — | **0** | **2,744.994** | SDK `18a8a27a` (`succeeded`) |
| Dec 10, 22:23 | `AutoScientist` (`bca95526`, `google/gemma-4-31B-it`, `20K+15K` = `48K` eff., `5` iters) on `18a8a27a` | — | **450** | **2,294.994** | SDK `bca95526` + `$1,075` delta (`media_1796922269396_844cb7a8.png`) |
| Dec 10, 22:24 | `datasets.adapt` (`ab1db46c`, native `preference_pairs` + `11K` expand = `12.5K` DPO pairs) | — | **125** | **2,169.994** | SDK `ab1db46c` (`167` min est.) |
| Dec 10, 22:24 | `datasets.invent` (`2ab300b6`, `indic_counsel_invent_stem_5000`, `5,000` STEM + Higher Ed rows) | — | **500** | **1,669.994** | `media_1796922269396_844cb7a8.png` + `$13,442.01` meter |
| Dec 10, 22:37 | `AutoScientist` (`5526dc8c`, `google/gemma-4-31B-it`, `15K+12K`, `5` iters) on `0dfff4fc` (`score 8.45`) | — | **270** | **1,399.994** | `media_1796922544575_f9825da5.png` + SDK `5526dc8c` |
| Dec 10, 23:38 | Friend referral signups (`+4,750`) + meter settled **`$14,172.01`** (`+$730.00`) | **+4,750** | — | **6,149.994** | `media_1796926111364_7579b22e.jpg` |
| Dec 10, 23:41 | `datasets.invent` (`e821d629`, `indic_counsel_invent_apex_5000`, `5,000` rows) | — | **500** | **5,649.994** | SDK `e821d629` (`succeeded`, `score 8.8`) |
| Dec 10–11 | `AutoScientist` (`299932d1`, `39535445` `aug`, `62.57%`) + `datasets.adapt` (`53e8805f`, **Grade A `9.0`**, `33%` percentile) | — | **650** | **4,999.994** | `media_1796928397454_1ee08177.jpg` (`5,499.994` -> `5,049.994`, `$15,587.01` meter) |
| Dec 12, 17:15 | `b09b86e4` (`v5_apex_1500_sft` **`73.67%`**) & `5526dc8c` (`68.21%`) succeeded; launched `80964542` (`53e8805f` Grade A, `67.86%`), `70bb0e9c` (`8.9`), `e7f83ed0` (`7.0`) | — | **~400** | **4,649.994** | SDK (`media_1797160239796_af4dd58a.jpg`, `$16,437.01` meter) |
| Dec 13, 15:08 | Launched `AutoScientist` `1c36fd42` (`google/gemma-4-31B-it`, `25K+15K`, `5` iters) on `70bb0e9c` | — | — | **4,649.994** | SDK `1c36fd42` (before Dec 13 `401`/`403` accidental account flag; escalated to `andrija@adaptionlabs.ai`) |

> # TOTAL DEC 1–13 SETTLED USAGE: **`$16,437.01`** (`6,248.01` settled post-Week-2; Grade A `9.0` on `53e8805f`, `73.96%` `d7264e8f`, `73.67%` `b09b86e4`, `71.04%` `aa57627d` LoRA) | PRE-LOCK BALANCE: **`4,649.994 CREDITS`**

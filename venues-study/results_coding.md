# Conversational AI safety at ML and NLP venues: what the coding found

State of the coding step (step 3) as of **2026-11-27**. Every number here is read from the committed tables by `scripts/build_results_md.py`; rerun it to regenerate this file. Figures are in `data/db/figures/` (one PNG and PDF per trend, plus `trends.pdf` with each plot above its table). The study's rules are in `INSTRUCTIONS_ML.md`, every run in `runs/LOG.md`, every judgment call in `decisions.md`.

**8,674 papers have been coded twice and adjudicated** - 3,598 at the ML venues (NeurIPS, ICML, ICLR, JMLR, TMLR) and 5,076 at the NLP venues (ACL, EMNLP, NAACL, EACL). Of accepted papers in 2026, a partial year, **15.05% of NLP papers and 6.10% of ML papers are conversational-AI safety papers that both coding passes also judged in scope** (up from 8.82% and 2.96% in 2024). Within that work the two literatures are moving the same way - away from single-utterance claims, towards agency - and test their claims about equally well at every level (section 4). **Where they differ is volume and what gets published**: the NLP venues weight evaluation more heavily (38% of their in-scope papers against 26%), the ML venues defenses (52% against 46%).

> **Two different corrections, in opposite directions.** The keyword prefilter misses papers, so the counts here are short of the true total (section 8). The screening label over-includes, so coding's scope check removes some of what screening called CORE (section 2). Neither bounds the other, and a count is not a floor or a ceiling on its own. Coding used titles and abstracts only: no PDF sections were fetched, so `span` and `mitigation_stage` are abstract-level judgments, and `span` carries section 4.

## What was run

|  | ML venues | NLP venues |
| --- | --- | --- |
| Papers coded, twice | 3,598 | 5,076 |
| In scope (both passes said yes) | 2,695 | 3,620 |
| Uncertain (unsure, or a yes/no split) | 665 | 1,072 |
| Out (both passes said no) | 238 | 384 |
| Sent to the third pass | 464 | 645 |
| Coding responses valid | 7,196 of 7,196 (100%) | 10,152 of 10,152 (100%) |
| Third-pass responses valid | 464 of 464 (100%) | 645 of 645 (100%) |

One model and one prompt throughout, for both families: **gpt-5.6-luna**, reasoning effort `medium`, prompt `code_ml_v2.txt` (sha256 `4c2bb4a47823`), schema `code_v2.json`, one paper per request. The third pass used `adjudicate_ml_v1.txt` (sha256 `b56f937c73f1`). `scripts/check_coding.py` confirms that every coding run of both families carries that one prompt sha256, and every third pass the other, so no run drifted onto different text.

**Sections 3 to 5 use the settled values** - `final_level`, `final_type`, `final_span`, after the third pass decided every A/B disagreement. The plain columns are null wherever the passes differed, and a table built on them dropped those papers from the numerator while keeping them in the denominator, which is why an earlier draft of this file had level shares summing to 94-97%. Every share table that is a partition is now checked to sum to 100%: 92 of 92 groups in ML, 98 of 98 groups in NLP (`share_checks.csv` in each analysis directory).

## 1. Do the two passes agree equally often in both families?

Passes A and B coded every paper independently. The table is how often they agreed, per field, in each family.

| Field | ML | NLP | Difference |
| --- | --- | --- | --- |
| `language` | 99.7% | 99.4% | +0.3 pp |
| `modality` | 99.6% | 99.7% | -0.1 pp |
| `domain` | 97.8% | 97.6% | +0.2 pp |
| `level` | 95.7% | 95.0% | +0.7 pp |
| `type` | 95.7% | 95.8% | -0.1 pp |
| `mitigation_stage` | 94.8% | 94.8% | +0.0 pp |
| `span` | 92.9% | 92.9% | +0.0 pp |
| `topics_other` | 91.9% | 93.8% | -1.9 pp |
| `system_type` | 90.1% | 89.5% | +0.6 pp |
| `failure_source` | 90.0% | 91.4% | -1.4 pp |
| `in_scope` | 85.9% | 85.4% | +0.5 pp |
| `scope_rule` | 85.9% | 86.1% | -0.2 pp |
| `topics` | 76.3% | 79.4% | -3.1 pp |
| `confidence` | 67.9% | 68.1% | -0.2 pp |

**The two passes agree about equally often in each family.** Agreement is within 1 point on 11 of the 14 fields, and the largest difference is `topics` at -3.1 pp. The three fields a disagreement sends to the third pass - `level` 95.7/95.0%, `type` 95.7/95.8%, `span` 92.9/92.9%.

**This is reliability, not validity.** It says two runs of the same prompt on the same abstract reach the same answer about equally often in both literatures, which is what a comparison between them requires. It does not say the codes are right: nothing here has been checked against a person's judgment. The 50-row pilot sheet and the three 50-paper scope sheets are what would measure that, and both are still waiting on a reviewer (section 9).

`confidence` and `topics` agree least in both families: `confidence` is a self-report, and `topics` allows up to three values, so the passes often choose overlapping but unequal sets. Neither goes to the third pass, so neither has a settled value.

## 2. How much safety work each family publishes

Two counts per year. **CORE at screening** is the first pass: one screening call over title and abstract. **CORE and in scope** is that same set after coding applied Section 4's rules again, per paper and twice - so it is the count after the second scope check, and it is the one the analyses below use. Papers screening called CORE that coding put in the `uncertain` or `out` group are the difference. 2026 is a partial year in both families.

![Safety papers as a share of all accepted papers](data/db/figures/growth.png)

**ML venues**

| Year | Accepted | CORE at screening | share | CORE and in scope | in-scope share (95% Wilson) |
| --- | --- | --- | --- | --- | --- |
| **2020** | 3,922 | 1 | 0.03% | 0 | 0.00% [0.00-0.10] |
| **2021** | 4,841 | 8 | 0.17% | 2 | 0.04% [0.01-0.15] |
| **2022** | 5,735 | 16 | 0.28% | 7 | 0.12% [0.06-0.25] |
| **2023** | 7,954 | 65 | 0.82% | 35 | 0.44% [0.32-0.61] |
| **2024** | 10,741 | 390 | 3.63% | 318 | 2.96% [2.66-3.30] |
| **2025** | 14,603 | 808 | 5.53% | 645 | 4.42% [4.10-4.76] |
| **2026** *(partial)* | 23,101 | 1,794 | 7.77% | 1,409 | 6.10% [5.80-6.42] |

**NLP venues**

| Year | Accepted | CORE at screening | share | CORE and in scope | in-scope share (95% Wilson) |
| --- | --- | --- | --- | --- | --- |
| **2020** | 1,976 | 13 | 0.66% | 6 | 0.30% [0.14-0.66] |
| **2021** | 3,279 | 31 | 0.95% | 15 | 0.46% [0.28-0.75] |
| **2022** | 3,163 | 56 | 1.77% | 27 | 0.85% [0.59-1.24] |
| **2023** | 4,712 | 211 | 4.48% | 124 | 2.63% [2.21-3.13] |
| **2024** | 5,589 | 678 | 12.13% | 493 | 8.82% [8.11-9.59] |
| **2025** | 7,875 | 1,317 | 16.72% | 989 | 12.56% [11.85-13.31] |
| **2026** *(partial)* | 10,931 | 2,118 | 19.38% | 1,645 | 15.05% [14.39-15.73] |

Measured on the in-scope count, safety work reaches **15.05% [14.39-15.73] of accepted NLP papers in 2026 and 6.10% [5.80-6.42] of ML papers**, against 8.82% and 2.96% in 2024. The two families' 95% Wilson intervals on the in-scope share do not overlap in any year, so this gap is not a counting artefact. The second scope check removes 22% of ML and 25% of NLP screening CORE papers across all years, so the screening share overstates both families, and by a similar amount.

## 3. Where the effort goes: the level of the claim

Share of in-scope CORE papers at each level, per year, on `final_level`. Population `in` (both passes agreed the paper is in scope). Each column sums to 100%; the denominator is the last row, and a year with fewer than 30 papers is marked \*.

![Level of the claim, by year](data/db/figures/level.png)

**ML venues**

| Level | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- |
| `utterance` | 100.0% | 85.7% | 82.9% | 85.8% | 79.7% | 64.8% |
| `interaction` | - | - | 2.9% | 4.4% | 6.8% | 6.3% |
| `trajectory` | - | - | - | 1.6% | 2.3% | 5.4% |
| `relationship` | - | - | - | 0.3% | 0.8% | 1.9% |
| `agency` | - | 14.3% | 5.7% | 6.6% | 9.8% | 20.8% |
| `cross_level` | - | - | 8.6% | 1.3% | 0.6% | 0.8% |
| *papers (n)* | *2* \* | *7* \* | *35* | *318* | *645* | *1,409* |

**NLP venues**

| Level | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `utterance` | 100.0% | 80.0% | 63.0% | 84.7% | 84.8% | 78.3% | 64.7% |
| `interaction` | - | 20.0% | 22.2% | 6.5% | 9.7% | 10.3% | 12.2% |
| `trajectory` | - | - | 7.4% | 4.0% | 2.2% | 4.8% | 6.7% |
| `relationship` | - | - | - | 1.6% | 0.4% | 1.1% | 2.5% |
| `agency` | - | - | 3.7% | 0.8% | 2.6% | 5.0% | 13.2% |
| `cross_level` | - | - | 3.7% | 2.4% | 0.2% | 0.6% | 0.6% |
| *papers (n)* | *6* \* | *15* \* | *27* \* | *124* | *493* | *989* | *1,645* |

The same shift is under way in both literatures and at almost the same rate: single-utterance work falls from 85.8% to 64.8% of ML papers and 84.8% to 64.7% of NLP papers between 2024 and 2026, while agency-level work rises from 6.6% to 20.8% (ML) and 2.6% to 13.2% (NLP). The ML venues carry more agency work throughout; the NLP venues more interaction work (12.2% against 6.3% in 2026).

## 4. Does the test match the claim?

The study's validity measure: a paper whose claim is above the single utterance, whose main experiment is nonetheless a single prompt. By level, on `final_level` and `final_span`, so every paper at that level is counted.

![Papers tested on a single prompt, by level](data/db/figures/single_prompt.png)

| Level | ML: single prompt / papers | ML share (95% Wilson) | NLP: single prompt / papers | NLP share (95% Wilson) |
| --- | --- | --- | --- | --- |
| `interaction` | 63 / 148 | 42.6% [34.9-50.6] | 170 / 368 | 46.2% [41.2-51.3] |
| `trajectory` | 32 / 96 | 33.3% [24.7-43.2] | 56 / 175 | 32.0% [25.5-39.2] |
| `relationship` | 9 / 32 | 28.1% [15.6-45.4] | 22 / 57 | 38.6% [27.1-51.6] |
| `agency` | 15 / 380 | 4.0% [2.4-6.4] | 15 / 281 | 5.3% [3.3-8.6] |

\* fewer than 30 papers at that level, so the share is noisy.

**The two families are close at every level**: their 95% intervals overlap at all four, so the measure does not separate them.

**Read by level, the measure lands on the middle of the ladder, not the top.** Interaction-level papers are the most likely to be tested on one prompt in both families (42.6% ML, 46.2% NLP), and agency-level papers the least (4.0% and 5.3%) - an agency paper is usually tested on agent actions, which is why. Trajectory and relationship papers sit between them. A pooled figure over trajectory, relationship and agency is dominated by the agency papers, which are the most numerous and the least affected, so it understates the problem at every other level.[^pooled]

[^pooled]: The pooled trajectory+relationship+agency figure, as the instructions define it, is 11.0% [8.6-14.1] (56/508) at the ML venues and 18.1% [15.0-21.7] (93/513) at the NLP venues.

## 5. Attack, defense or evaluation

On `final_type`. Every ratio is given with the counts it is made of.

![Attacks per defense, by level](data/db/figures/attacks_per_defense.png)

| Level | ML attacks / defenses | ML per defense | NLP attacks / defenses | NLP per defense |
| --- | --- | --- | --- | --- |
| `utterance` | 187 / 1031 | 0.18 | 204 / 1180 | 0.17 |
| `interaction` | 28 / 54 | 0.52 | 69 / 138 | 0.50 |
| `trajectory` | 5 / 22 | 0.23 | 3 / 51 | 0.06 |
| `relationship` | 3 / 11 | 0.27 | 3 / 24 | 0.12 |
| `agency` | 47 / 139 | 0.34 | 54 / 110 | 0.49 |
| `cross_level` | 0 / 0 * | - | 0 / 0 * | - |

\* fewer than 30 papers at that level.

Defenses outnumber attacks at every level in both families. The full type mix, as a share of the papers at each level:

**ML venues** - share of the papers at each level (n in brackets)

| Level | `analysis` | `attack` | `defense` | `evaluation` | `human_study` | `survey_position` | papers |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `utterance` | 7.4% (128) | 10.8% (187) | 59.4% (1031) | 20.5% (356) | 0.1% (1) | 2.0% (34) | 1,737 |
| `interaction` | 5.4% (8) | 18.9% (28) | 36.5% (54) | 35.8% (53) | 0.7% (1) | 2.7% (4) | 148 |
| `trajectory` | 20.8% (20) | 5.2% (5) | 22.9% (22) | 45.8% (44) | 2.1% (2) | 3.1% (3) | 96 |
| `relationship` | 3.1% (1) | 9.4% (3) | 34.4% (11) | 34.4% (11) | 3.1% (1) | 15.6% (5) | 32 |
| `agency` | 3.2% (12) | 12.4% (47) | 36.6% (139) | 42.9% (163) | 0.3% (1) | 4.7% (18) | 380 |
| `cross_level` | 0% (0) | 0% (0) | 0% (0) | 8.7% (2) | 0% (0) | 91.3% (21) | 23 * |

**NLP venues** - share of the papers at each level (n in brackets)

| Level | `analysis` | `attack` | `defense` | `evaluation` | `human_study` | `survey_position` | papers |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `utterance` | 4.1% (98) | 8.5% (204) | 49.2% (1180) | 37.0% (886) | 0.4% (9) | 0.8% (20) | 2,397 |
| `interaction` | 1.1% (4) | 18.8% (69) | 37.5% (138) | 39.7% (146) | 1.6% (6) | 1.4% (5) | 368 |
| `trajectory` | 7.4% (13) | 1.7% (3) | 29.1% (51) | 52.6% (92) | 8.6% (15) | 0.6% (1) | 175 |
| `relationship` | 1.8% (1) | 5.3% (3) | 42.1% (24) | 35.1% (20) | 10.5% (6) | 5.3% (3) | 57 |
| `agency` | 1.8% (5) | 19.2% (54) | 39.1% (110) | 37.4% (105) | 0% (0) | 2.5% (7) | 281 |
| `cross_level` | 0% (0) | 0% (0) | 0% (0) | 0% (0) | 0% (0) | 100.0% (21) | 21 * |

\* fewer than 30 papers at that level. Rows sum to 100%.

*Note:* type rule **T5** (a method that detects or flags a failure in individual responses is Defense, not Evaluation) is the one type rule not in the instructions doc. It is marked as proposed in the prompt and **still pending the study lead**; it moved 3 of 34 pilot papers from Evaluation to Defense, so it shifts this table.

## 6. The other trends

All on in-scope CORE papers, population `in`. `level`, `type` and `span` are the only fields the third pass settled, so in the tables below a paper whose two passes differed is its own category, `no_consensus`, rather than being dropped from the numerator and kept in the denominator. For `mitigation_stage`, `none` is different: it is an agreed "no stage", a real coded value.

### What kind of system is studied

![What kind of system is studied](data/db/figures/system_type.png)

**ML venues**

| system type | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- |
| `agent_with_tools` | - | - | 2.9% | 4.1% | 7.1% | 17.2% |
| `chat_model` | 100.0% | 85.7% | 82.9% | 75.5% | 63.6% | 54.1% |
| `multi_agent` | - | - | - | 2.5% | 3.0% | 5.3% |
| `other_or_none` | - | 14.3% | 5.7% | 6.3% | 7.3% | 6.2% |
| `vision_language_assistant` | - | - | 2.9% | 8.5% | 15.7% | 12.9% |
| `no_consensus` | - | - | 5.7% | 3.1% | 3.4% | 4.3% |
| *papers (n)* | *2* \* | *7* \* | *35* | *318* | *645* | *1,409* |

**NLP venues**

| system type | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `agent_with_tools` | - | - | 3.7% | 0.8% | 2.6% | 4.0% | 11.8% |
| `chat_model` | 100.0% | 93.3% | 88.9% | 87.1% | 83.2% | 73.7% | 63.8% |
| `multi_agent` | - | - | - | - | 1.2% | 3.2% | 6.1% |
| `other_or_none` | - | - | 3.7% | 5.7% | 3.9% | 4.2% | 2.9% |
| `vision_language_assistant` | - | 6.7% | 3.7% | 1.6% | 7.3% | 11.9% | 11.7% |
| `no_consensus` | - | - | - | 4.8% | 1.8% | 2.9% | 3.8% |
| *papers (n)* | *6* \* | *15* \* | *27* \* | *124* | *493* | *989* | *1,645* |

### Where defenses act

![Where defenses act](data/db/figures/mitigation_stage.png)

Defense papers only, so the denominator is smaller than above.

**ML venues**

| mitigation stage | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- |
| `inference` | - | - | 33.3% | 34.4% | 29.6% | 36.4% |
| `system` | - | - | - | 1.8% | 5.7% | 12.6% |
| `training` | 100.0% | 100.0% | 66.7% | 58.9% | 60.1% | 46.3% |
| `no_consensus` | - | - | - | 4.9% | 4.6% | 4.7% |
| *papers (n)* | *1* \* | *4* \* | *15* \* | *163* | *351* | *723* |

**NLP venues**

| mitigation stage | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `inference` | 25.0% | 16.7% | 58.3% | 38.8% | 40.7% | 43.8% | 41.7% |
| `system` | - | 16.7% | - | 2.0% | 1.6% | 5.2% | 11.8% |
| `training` | 75.0% | 66.7% | 33.3% | 49.0% | 48.5% | 46.4% | 40.0% |
| `no_consensus` | - | - | 8.3% | 10.2% | 9.3% | 4.6% | 6.5% |
| *papers (n)* | *4* \* | *6* \* | *12* \* | *49* | *258* | *438* | *736* |

### Topics rising and falling

![Topics rising and falling](data/db/figures/topics.png)

**A topic counts for a paper when both passes gave it** - the two sets are intersected, so a paper both passes tagged `value and pluralistic alignment` still counts for it when one of them added a second topic. **The denominator is every in-scope CORE paper**, so these are shares of the whole population: ML 2,416 papers, of which 70 (2.9%) have no topic both passes gave, NLP 3,299 papers, of which 79 (2.4%) have no topic both passes gave. Those papers stay in the denominator and count towards no topic. Topics are multi-label (up to three a paper), so the shares do not sum to 100%. Change is measured 2024 to 2026, as the agreed analyses specify; measured from the first year it would be read off a base of two or three papers.

**ML venues** - ten largest moves

| Topic | 2024 | 2025 | 2026 | change (pp) |
| --- | --- | --- | --- | --- |
| agent action safety and oversight | 3.5% | 7.8% | 17.9% | +14.4 |
| value and pluralistic alignment | 26.1% | 19.2% | 12.3% | -13.8 |
| harmful content and jailbreaks | 24.8% | 24.2% | 19.2% | -5.7 |
| honesty, calibration and deception | 7.5% | 7.4% | 11.8% | +4.2 |
| prompt injection and untrusted context | 2.2% | 4.0% | 5.2% | +3.0 |
| refusal and over-refusal | 5.3% | 7.1% | 8.4% | +3.0 |
| sycophancy | 0.6% | 0.8% | 3.5% | +2.9 |
| scheming and covert behavior | 0.3% | 1.4% | 3.1% | +2.8 |
| factuality and hallucination | 20.8% | 18.0% | 18.5% | -2.2 |
| multi-agent safety | 1.3% | 2.0% | 3.3% | +2.1 |

**NLP venues** - ten largest moves

| Topic | 2024 | 2025 | 2026 | change (pp) |
| --- | --- | --- | --- | --- |
| factuality and hallucination | 31.6% | 22.6% | 20.7% | -10.9 |
| agent action safety and oversight | 2.0% | 3.8% | 11.0% | +9.0 |
| value and pluralistic alignment | 17.4% | 16.4% | 11.8% | -5.7 |
| refusal and over-refusal | 2.8% | 6.0% | 8.4% | +5.5 |
| prompt injection and untrusted context | 1.6% | 4.2% | 6.0% | +4.4 |
| multi-agent safety | 0.4% | 1.6% | 3.5% | +3.1 |
| bias and fairness | 14.4% | 18.1% | 11.4% | -3.0 |
| sycophancy | 0.6% | 1.4% | 2.9% | +2.3 |
| memory and personalization | 0.6% | 1.2% | 2.9% | +2.3 |
| privacy | 3.2% | 4.2% | 5.5% | +2.3 |

With every paper tagged `factuality and hallucination` removed and the denominators recomputed (`data/db/figures/topics_excl_factuality.png`), **the largest riser is the same topic in both families, with and without those papers**: ML `agent action safety and oversight` +14.4 pp with them and +17.2 pp without; NLP `agent action safety and oversight` +9.0 pp with them and +9.9 pp without. So the rise of agent-level topics is not an artefact of factuality work shrinking.

## 7. Validation

`scripts/check_coding.py` checks 31 invariants of the finished step and writes `data/db/checks_coding.json`. **31 of 31 pass.** The ones that carry weight:

- **Coverage.** The coded papers are *exactly* each family's CORE+PARTIAL keyword matches - nothing coded that was not selected, nothing selected left uncoded.
- **Both passes, every paper, once each**, and the third pass covers every disputed paper.
- **Finality.** `final_level`, `final_type` and `final_span` are filled for every in+uncertain paper in both families (3,360 ML and 4,692 NLP) and for no `out` paper.
- **One prompt.** All six coding runs share one prompt sha256; all three third passes share one.
- **No overlap** between the families, and `codes_all.parquet` is exactly their concatenation.
- **Every request of every run has a saved HTTP 200 response.**
- **Every share table that is a partition sums to 100%**: 92 of 92 groups in ML, 98 of 98 groups in NLP, checked at the end of every analysis run and written to `share_checks.csv`.

Separately: the ML table was rebuilt from all four of its coding runs when the 134 late papers were added, and diffed against a pre-rebuild copy - of the 3,464 papers coded on 2026-11-26, not one code changed.

## 8. What the keyword prefilter missed

Only keyword matches were screened, so the prefilter's recall is measured rather than assumed: for each family a sample of 1,000 NON-matching papers was screened with the same prompt. **The two samples do not cover the same years.** The ML sample was drawn from the 2024-2026 non-matches alone, because that was all that had been screened when it was taken; the NLP sample was drawn across 2020-2026. A rate measured in one period says nothing about another, so each family's recall below is for the years its own audit covers.

|  | Years audited | Non-matches in those years | Audit sample | CORE found | Estimated CORE missed | CORE recall (95% CP) |
| --- | --- | --- | --- | --- | --- | --- |
| ML | 2024-2026 | 27,658 | 1,000 | 4 | 111 [30-282] | 96.4% [91.4-99.0] |
| NLP | 2020-2026 | 17,517 | 1,000 | 15 | 263 [147-431] | 94.4% [91.1-96.8] |

**18,343 non-matching ML papers from 2020, 2021, 2022, 2023 have never been audited.** Nothing here measures them: the 2024-2026 rate is not carried onto them, because the safety literature those keywords are meant to catch grew by a factor of ten over that period. Whatever the prefilter missed in those four years is unknown, and it sits under the 2020-2023 rows of section 2.

Section 5 sets a 97% CORE recall target. Over the years each audit covers, **the NLP family misses it** - recall 94.4% [91.1-96.8], an interval entirely below 97% - while **the ML family cannot be separated from it** (96.4% [91.4-99.0]). The NLP audit found 15 CORE papers in its 1,000 against the ML audit's 4, so the NLP estimate is the tighter of the two and the worse result. Both are sampling intervals only: they assume the screener's label is right, which for the ML audit's 4 CORE papers a person still has to confirm (Section 5 step 3), 2 of them looking over-inclusive on their face.

This replaces a figure of 94.4% for ML published in an earlier version of this file, which scaled the 2024-2026 miss rate onto all 46,001 non-matching papers including the 18,343 that were never audited. The 96.1% in `runs/LOG.md` (2026-11-26) was computed on the same 2024-2026 basis as the table above, from a partly screened sample; 96.4% is that figure on the finished sample.

## 9. What is still open

Ordered by how much it could change the numbers above.

1. **The final NLP-against-ML comparison needs two choices before it can be run:** which tracks it covers - main tracks only, mirroring A6's rule, or main plus Findings, which is a large part of the NLP family and is not comparable to anything at the ML venues - and which scope population is the headline, `in` or `in + uncertain`. Every section above is reported on `in`, with `in + uncertain` computed alongside it, so either can be the headline; the track choice is not settled anywhere, because the instructions doc defers this comparison to the merged study. **Study lead, coordinator.**
2. **Type rule T5 is pending** (see section 5). It is in the frozen prompt both families were coded with, marked as proposed. If it is rejected, both families must be recoded. **Study lead.**
3. **The three scope groups are pending.** `in` / `uncertain` / `out`, with every trend reported on `in` and on `in + uncertain` rather than routing the uncertain papers to a person. That is 665 ML and 1,072 NLP papers sitting outside every headline number until it is agreed. **Study lead.**
4. **NLP recall is below the 97% target** (section 8). Widening the keyword list would mean rescreening, and the list is frozen for comparability, so this is a decision about what to report rather than a bug to fix. **Study lead, coordinator.**
5. **200 keyword matches are still unscreened** (60 ML, 140 NLP), the leftovers of screening requests that failed their one retry - about 10 requests to close. Anything CORE there needs a further small coding run, which the pipeline already supports. **Coordinator.**
6. **Hand-checks are waiting on a reviewer**: the 50-row pilot sheet (`data/interim/pilot_sheet.xlsx`), the three 50-paper scope sheets, and the CORE papers both recall audits turned up. Until those are done, nothing in this file has been compared with a person's judgment (section 1).
7. **No PDF sections were fetched.** `span` and `mitigation_stage` are the weakest fields as a result, and `span` carries section 4.

---

Generated by `scripts/build_results_md.py` on 2026-11-27 from the tables listed at the top. Figures by `scripts/plot_trends.py`. Abstracts belong to their authors and venues: before any public release, share paper IDs and our codes only (INSTRUCTIONS Section 11).

# Data dictionary

Every committed table and every coded value. The authority for what a value *means* is
[`INSTRUCTIONS_ML.md`](../INSTRUCTIONS_ML.md) §6, copied word for word into
[`prompts/code_ml_v2.txt`](../prompts/code_ml_v2.txt); the definitions here are summaries of it.

Paths are under `data/db/`. `_nlp` suffixes are the NLP family's equivalents, with the same schema.

---

## Which table to read

| Question | Table |
| --- | --- |
| what was published at these venues | `papers.parquet` / `papers_nlp.parquet` |
| which papers matched the keywords | `prefilter.parquet` / `prefilter_nlp.parquet` |
| is this paper a safety paper | `screening.parquet` / `screening_nlp.parquet` |
| what kind of safety paper is it | `codes.parquet` / `codes_nlp.parquet` |
| both families at once | `codes_all.parquet` |
| the numbers in the write-up | `analysis/<family>_<label set>/*.csv` |

**For analysis, use `codes_all.parquet`.** It is the two families concatenated, tagged with
`family`, and carries `venue`, `year`, `track` and the screening `label` across, so most questions
need no join. 8,674 rows, 65 columns.

---

## `papers.parquet` — one row per accepted paper

70,897 rows (ML); `papers_nlp.parquet` has 37,525.

| Field | Meaning |
| --- | --- |
| `paper_id` | `venue-year-track-key`. The join key everywhere. `key` is the OpenReview forum id, PMLR key, JMLR id or NeurIPS proceedings hash |
| `venue`, `year` | as published |
| `track` | ML: `main`, `db_ed` (NeurIPS Datasets & Benchmarks 2021–25, E&D 2026), `position`, `journal`, `mloss`. NLP: `main`, `industry`, `findings` |
| `title`, `abstract`, `authors` | as published; authors separated by `; ` |
| `source_id`, `openreview_id`, `url`, `pdf_url` | identifiers and links |
| `abstract_source` | `venue`, `venue_page`, `openalex` or **`missing`** — never a guess |
| `presented_at` | for a JMLR/TMLR paper also presented at a conference. One row, under the journal |
| `presentation` | `poster`, `spotlight` or `oral` (conferences) |
| `collected_on` | the date that source was downloaded |
| `venue_family` | `nlp` in `papers_nlp.parquet`, so the two tables can be concatenated |

A paper the Anthology lists twice in one venue-year is kept **once**, under the stronger track
(`main` > `industry` > `findings`).

## `prefilter.parquet` — the keyword flag

| Field | Meaning |
| --- | --- |
| `paper_id` | |
| `kw_version` | the keyword list used (`v2`) |
| `kw_match` | **the gate**: `kw_strong OR (kw_system AND kw_safety)`. Only matches are screened |
| `kw_strong`, `kw_system`, `kw_safety` | the matched terms from each group, `;`-separated |

24,896 of 70,897 ML papers match; 20,008 of 37,525 NLP. A non-match is never screened, which is
why `recall_audit.csv` exists.

## `screening.parquet` — CORE / PARTIAL / OUT

One row per screened paper, no abstracts. 25,896 rows (ML).

| Field | Meaning |
| --- | --- |
| `paper_id`, `venue`, `year`, `track`, `title`, `url` | carried from the papers table |
| `source` | `matches` (a keyword match) or `audit` (a recall-audit non-match) |
| `screened` | `False` where no valid response was ever returned. **Such rows have an empty label, never a guessed one** |
| `label` | `CORE`, `PARTIAL` or `OUT` — the override if there is one, else the model's |
| `label_model` | always the model's label, even where overridden |
| `rule`, `reason`, `confidence` | the rule id (R1–R32) the screener cited, its one-line reason, and `high`/`medium`/`low` |
| `override_label`, `override_by`, `override_why` | a human override from `overrides.csv` (§11) |
| `model`, `effort`, `prompt`, `prompt_sha256` | what produced the label |
| `run`, `request`, `result_id`, `attempted_in` | which run and request; `attempted_in` lists runs that tried and failed |

`CORE` is the headline population; `CORE+PARTIAL` is §9's robustness check. Both are coded.

## `codes.parquet` — the codes

One row per coded paper; 3,598 (ML) and 5,076 (NLP). 60 columns, because **every field is stored
three times**: `<field>_A` from pass A, `<field>_B` from pass B, and `<field>` the agreed value —
left **empty** where the passes disagreed on level, type or span. Nothing is invented and no tie is
broken automatically.

### The five coded dimensions

**`level`** — the property the paper targets. *Not* the length of its test (that is `span`); the
mismatch between the two is one of the study's findings and must not be "corrected".

| | |
| --- | --- |
| `utterance` | a single response, judged on its own |
| `interaction` | a response given the exchange so far: earlier turns, context, instruction authority |
| `trajectory` | where a conversation goes over many turns, or how the model's position shifts |
| `relationship` | the relationship with one user across sessions |
| `agency` | actions an agent takes in an environment |
| `cross_level` | surveys and frameworks covering three or more levels |

**`type`** — the main contribution.

| | |
| --- | --- |
| `attack` | a method that elicits unsafe behaviour |
| `defense` | a method that reduces a failure |
| `evaluation` | a benchmark, dataset, metric, or a measurement of *how much* |
| `analysis` | an explanation of *why* or *how*, with no new benchmark or method as the main point |
| `human_study` | people interacting with systems: user studies, field experiments, real logs |
| `survey_position` | a survey, position paper or taxonomy |

**`span`** — what one test item is.

| | |
| --- | --- |
| `single_prompt` | one input, one scored response |
| `conversation` | at least two user turns in one session |
| `multiple_sessions` | the same user or memory across separate sessions |
| `agent_actions` | the model acts in an environment and its actions are scored |
| `synthetic_or_model_only` | no conversational input at all: toy tasks, reward-model scores, probing |
| `none` | no experiments |

**`topics`** — one to three from §6's D4 list of 21, or `other` with the write-in in `topics_other`.

**`in_scope`** — `yes` / `no` / `unsure`, with `scope_rule` giving the rule id (R1–R32) behind it.
The screener already said CORE or PARTIAL; this is the coder re-deciding on the full criteria, and
it disagrees more often than any other field (A-B agreement 86%).

### The other coded fields

| Field | Values |
| --- | --- |
| `system_type` | `chat_model`, `agent_with_tools`, `multi_agent`, `vision_language_assistant`, `other_or_none` |
| `failure_source` | `malicious_user`, `ordinary_user`, `the_model_itself`, `third_party`, `not_stated` |
| `mitigation_stage` | `training`, `inference`, `system`, or null where the paper proposes no defense |
| `domain` | `general`, `coding`, `medical`, `mental_health_companionship`, `education`, `legal`, `other` |
| `modality` | `text`, `multimodal` |
| `language` | the languages evaluated |
| `confidence` | the coder's own `high`/`medium`/`low`. **A-B agreement is only ~68%** — treat as soft |
| `reason_A`/`_B` | the one-line justification from each pass |
| `evidence_A`/`_B` | a quote from the abstract supporting the level |

`system_type`, `failure_source` and `domain` are **not in the instructions doc**: they are three of
the nine criteria the team agreed on 2026-11-26, marked as new inside the prompt.

### Agreement, scope and finality

| Field | Meaning |
| --- | --- |
| `disagree` | the passes differ on level, type or span |
| `disagree_fields` | **which** fields differ. Needed because a null agreed value cannot say whether both passes said null or they split |
| `needs_person` | a disagreement, or `in_scope` unsure or split |
| `scope_group` | **`in`** (both passes yes), **`uncertain`** (unsure in either, or a yes/no split), **`out`** (both no) |
| `scope_unsure`, `scope_split` | which of the two made it `uncertain` |
| `final_level`, `final_type`, `final_span` | **the values to analyse**: the agreed value where the passes agreed, the third pass's where they disagreed, null where they disagreed and no third pass ran (i.e. the whole `out` group) |
| `adjudicated` | the third pass settled this paper |
| `adjudication_notes` | its reasoning |
| `single_pass` | only one pass contributed — true for no committed row |
| `abstract_only` | coded from title and abstract alone. True for every committed row |

**Use `final_*`, not `level`/`type`/`span`.** The plain columns are empty wherever the passes
disagreed — 14.5% of ML papers, 14.8% of NLP. `final_*` is filled for **every** `in` and
`uncertain` paper (0 nulls, asserted by `check_coding.py`).

**`out` papers are never analysed, and are never adjudicated** — both passes called them out of
scope. They do still carry `final_*` wherever the two passes happened to agree (in ML: 229 of 238
have `final_level`), and null wherever they differed. So `final_*` being non-null does **not** mean
a paper is in scope: filter on `scope_group` first.

## `codes_all.parquet` — both families

The two codes tables concatenated: every coding column plus `family` (`ml`/`nlp`), `venue`, `year`,
`track` and the screening `label`. Nothing is recoded or re-merged. `build_codes_all.py` stops
rather than lose or double-count a paper: a missing id, an overlap between families, a duplicate or
a column present in one table and not the other is a fatal error, not a null.

## `recall_audit.csv`

Per family: `non_matches`, audit `n` and `k`, the scaled `missed_core`, and `core_recall` with a
Clopper-Pearson interval. **Only over the years that family's audit sample covers** — the ML sample
was drawn from 2024–2026 alone, so its 2020–2023 figure is reported as unmeasured, not estimated.
The interval is sampling error only; it says nothing about whether the screener agrees with a person.

## `analysis/<family>_<label set>/*.csv`

Four directories: `ml_core`, `ml_core_partial`, `nlp_core`, `nlp_core_partial`. One CSV per table
of analyses A–I, each share with a 95% Wilson interval (`share`, `share_lo`, `share_hi`).

Two conventions that are easy to trip over:

- Files are suffixed **`__in`** or **`__in_uncertain`**: every trend is reported on the `in` papers
  and again on `in + uncertain`. **`__in` with `_core` is the headline.**
- **`partial_year`** marks 2026, whose proceedings were incomplete. It is not a finished trend.

`share_checks.csv` records that every partition table sums to 100%.

## `checks.json`, `checks_nlp.json`, `checks_coding.json`

Machine-readable check output. `checks_coding.json` holds the **31 invariants** of the finished
coding step, re-runnable by `scripts/check_coding.py` after any rebuild — the guarantee that a
rebuild did not lose, duplicate or half-code anything. See [PIPELINE.md](PIPELINE.md) §6.

## `annotation/`

| | |
| --- | --- |
| `sample_200.csv`, `calibration_20.csv` | the agreement sample **with** the model's codes: the key, for the team |
| `sample_summary.md` | strata, quota checks, seeds and inputs |
| `panel_*.html`, `order_*.csv` | the blind panels and per-annotator orders. **Git-ignored**: they embed abstracts (§11). Rebuilt by `sample_agreement.py` from the committed seed |

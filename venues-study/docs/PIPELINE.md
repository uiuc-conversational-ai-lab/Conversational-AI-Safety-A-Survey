# The pipeline, end to end

How a paper gets from a conference's accepted-paper list to a number in
[`results_coding.md`](../results_coding.md), and how to re-run or extend any part of it.

The study's rules are in [`INSTRUCTIONS_ML.md`](../INSTRUCTIONS_ML.md) — the export of the shared
instructions doc, and the authority for every decision below. This document describes the
machinery; where the two disagree, the instructions doc wins and the machinery is wrong.

Companion documents:

| | |
| --- | --- |
| [EXTENDING.md](EXTENDING.md) | adding ICLR 2027, NAACL 2027, or a new venue |
| [DATA_DICTIONARY.md](DATA_DICTIONARY.md) | every table and every coded value |

---

## 1. Shape of the thing

Two **venue families**, collected and analysed separately with identical rules:

- **ML** — NeurIPS, ICML, ICLR (2020–2026), JMLR (2020–2026), TMLR (2022–2026). 70,897 papers.
- **NLP** — ACL, EMNLP, NAACL, EACL (2020–2026), from the ACL Anthology. 37,525 papers.

The NLP venues are outside this study's own scope (instructions §2, because a parallel NLP study
covers them). They were added on 2026-11-26 as a second family and kept in **their own tables**
(`papers_nlp`, `screening_nlp`, `codes_nlp`) precisely so that every ML number stayed exactly what
it had been. They are screened and coded with the same frozen prompts, so the two are comparable.
Nothing in the pipeline merges them except `build_codes_all.py`, which only concatenates and tags.

Five stages:

```
  1  Database     every accepted paper of every venue-year, with abstracts
                        |
  2  Screening    keyword prefilter  ->  CORE / PARTIAL / OUT per paper
                  + a recall audit that measures what the prefilter missed
                        |
  3  Coding       pass A  and  pass B, independently, over CORE+PARTIAL
                  -> third pass over every disagreement on level, type or span
                        |
  4  Agreement    200-paper human sample, five blind panels   [waiting on annotators]
                        |
  5  Analysis     A-I per family and label set -> 9 figures -> results_coding.md
```

Each stage reads the previous stage's committed tables, so a stage can be re-run without
re-running the ones before it.

## 2. Driving it

The `repro` module knows the order, so you do not have to remember it:

```bash
python -m repro status                 # what is built, what is stale
python -m repro plan  --stage 3        # the commands for one stage, runs nothing
python -m repro run   --stage 5 --confirm
python -m repro scope                  # the venue-years in scope
python -m repro verify                 # the committed checks
python -m repro provenance --out prov.json
python -m repro selftest               # the module's own checks
```

`repro run` runs only the local, free, deterministic steps. It **never** sends a paid model
request: screening, coding and adjudication are marked `llm`, and `plan` prints their recipe for a
person to run with a model id and a reachable endpoint. Human steps are marked `human`.

Everything `repro` does, you can also do by calling the script in `scripts/` yourself; the module
adds ordering, state and documentation, not behaviour.

## 3. What is frozen

These are the study's instruments. Changing one makes new results incomparable with old ones, so
each is pinned by hash and `scripts/check_coding.py` asserts that every run used the same one.

| Artifact | sha256 | What it fixes |
| --- | --- | --- |
| `prompts/keywords_v2.txt` | — | which papers are screened at all |
| `prompts/screen_ml_v1.txt` | — | CORE / PARTIAL / OUT, rules R1–R32 |
| `prompts/screen_ml_v1b.txt` | — | v1 plus one output instruction; labelled most papers |
| `prompts/code_ml_v2.txt` | `4c2bb4a4…` | every coded field, rules R1–R32 + L1–L8 + T1–T5 |
| `prompts/adjudicate_ml_v1.txt` | `b56f937c…` | the third pass over disagreements |
| `schemas/code_v2.json` | — | the validator; its topic enum is extracted from the prompt |

The prompts are **generated** from the instructions doc, not written by hand:
`make_screen_prompt.py` and `make_code_prompt.py` copy §4 and §6 word for word and extract the
topic enum in the same run, so prompt and validator cannot drift apart. `make_screen_prompt.py`
refuses to overwrite an existing prompt whose content differs.

Model: every committed run used **`gpt-5.6-luna`**, `reasoning_effort: medium`, through the
OpenAI-compatible backend (`LLM_BASE_URL`, `LLM_API_KEY`; never stored in the repo).
`temperature 0`, which the instructions ask for, is **not applied** — current models reject the
parameter — so the model id, effort and prompt hash are recorded instead. See `decisions.md`.

## 4. Stage 1 — the database

**Goal:** one row per accepted paper per venue-year, with its abstract. No paper invented, no
abstract guessed; a gap is recorded as a gap.

Sources, one script each:

| Venue | Source | Script |
| --- | --- | --- |
| NeurIPS, ICLR | the conference's own virtual-site JSON export | `download_virtual.py` |
| NeurIPS 2026, ICLR 2026 abstracts | each paper's page (the exports carry none) | `fetch_virtual_abstracts.py` |
| ICML | PMLR volume bibliographies, which carry abstracts | `download_pmlr.py` |
| ICML position track | icml.cc virtual export (the only source that marks it) | `download_virtual.py` |
| JMLR | jmlr.org volume index and abstract pages | `download_jmlr.py` |
| TMLR | OpenReview API, **read-only**, owner's account | `download_tmlr_openreview.py` |
| NeurIPS 2021 D&B | its own proceedings site (absent from the export) | `download_neurips_dnb2021.py` |
| ACL, EMNLP, NAACL, EACL | ACL Anthology XML collections | `download_acl_anthology.py` |

Then `build_conferences.py`, `build_icml.py`, `build_journals.py` produce per-source interim
tables, and `build_database.py` assembles `data/db/papers.parquet`, `counts.csv` and
`data/db/checks.json`. The NLP family is `build_nlp.py` → `papers_nlp.parquet`.

Things worth knowing:

- **Raw downloads are untouched and git-ignored**; their manifests and checksums are committed.
  `data/raw/pmlr/SHA256SUMS` pins the ICML bibliographies: `download_pmlr.py` re-downloads and
  checks against it, and a volume whose bytes changed is **reported, never overwritten**, because
  the published counts rest on it.
- **`counts.csv` is a comparison, not a count.** It puts our number per venue-year-track next to
  the official number in `official_counts.csv`, with the gap. A venue-year with no official number
  reads `no official number yet` — that is a missing check, not agreement.
- **A journal paper also presented at a conference is one row**, under the journal, with
  `presented_at` filled. `build_database.py` resolves this by normalised title.
- **NAACL and EACL do not run every year.** NAACL: no 2020, 2023, 2026. EACL: no 2020, 2022, 2025.
  These are facts about the venues, declared in `config/scope.toml` as `not_held` and recorded by
  the downloader in `data/raw/acl_anthology/MISSING`. A missing collection is never an error.
- **2 abstracts are missing** in the ML family (ICLR 2026, not on OpenReview) and **614** in the
  NLP family. Papers with no abstract are screened on the title alone.

## 5. Stage 2 — screening

**Goal:** a CORE / PARTIAL / OUT label for every paper that could plausibly be in scope.

### 2a. Keyword prefilter — `prefilter.py`

`prompts/keywords_v2.txt`, over title + abstract, case-insensitive, stems matched inside words.
A match is `strong OR (system AND safety)`. Matches: **24,896 of 70,897** ML papers, **20,008 of
37,525** NLP papers.

The prefilter is the **only** reason a paper is never screened, so its recall is measured rather
than assumed.

### 2b. Screening — `screen.py`

20 papers per request, title and abstract only, prompt `screen_ml_v1b.txt`. Every raw response is
saved untouched under `runs/<run>/`. The subcommands run in order:

```
prepare -> run -> validate -> retry (at most once) -> run -> validate
```

**Stop rule (§7):** `validate` exits non-zero if more than 2% of requests still fail after the
single retry. A request that never produced a valid response leaves its papers `screened = False`
with an empty label — never a guessed one.

Because 20 papers share a request, a model that copies a `paper_id` back wrongly could silently
move a label to another paper. `screen.py` therefore **matches rather than overwrites**: a returned
id absent from the request is accepted only if it is within two edits of exactly one requested id
that still has no row. Ambiguous or duplicate rows stay failures. (Coding sends one paper per
request and takes identity from the `custom_id` instead, so the problem cannot arise there.)

`build_screening.py` assembles `data/db/screening.parquet` from the validated runs. **Which runs**
is not obvious and matters: the ML table is built from **seven**, including the 2020–2023 screening
and the `fix160` recovery. They are declared in `[runs.ml]` in `config/scope.toml`; the script
takes its default from there.

Human overrides go in `overrides.csv` (`paper_id, field, old, new, who, why`); the model's label is
kept in `label_model` and `label` is the override where one exists.

Current state: ML **CORE 3,086 / PARTIAL 516 / OUT 22,234**, 60 unscreened.
NLP **CORE 4,439 / PARTIAL 654 / OUT 15,775**, 140 unscreened. The 200 unscreened papers are the
leftovers of requests that failed their one retry.

### 2c. Recall audit — `recall_audit_sample.py`, `recall_audit.py`

1,000 prefilter **non**-matches per family, stratified by venue, screened with the same prompt.
The CORE papers found there are the misses; scaled by the sampling fraction they estimate the
misses in the whole non-matching set. Interval: Clopper-Pearson, sampling error only.

**CORE recall 96.1% (90.7–98.9%)**, about 120 missed CORE papers — **below the instructions' 97%
target**, and an open item. The audit is computed only over the years the sample covers: the ML
sample was drawn from 2024–2026 alone, so 2020–2023 recall is **unmeasured**, and reported as
unmeasured rather than given an estimate. The NLP keywords are measurably leakier than the ML ones
(15 CORE per 1,000 non-matches against 4).

## 6. Stage 3 — coding

**Goal:** the study's codes for every CORE and PARTIAL paper. See
[DATA_DICTIONARY.md](DATA_DICTIONARY.md) for what each field means.

### Two independent passes — `coding.py`

One paper per request, title and abstract only, prompt `code_ml_v2.txt`. Passes A and B put the
papers in **different orders** (§7), derived from a hash of `paper_id` with the pass letter — so
each pass is reproducible and the two genuinely differ. Pass B is prepared with `--same-as RUN_A`,
which reads that run's sample and asserts the paper sets match.

Same subcommand sequence and same 2% stop rule as screening. `run` is **resumable**: a request with
an HTTP 200 already saved is skipped, which is how the long runs survived repeated VPN drops.

`--exclude-coded` skips papers already coded. **This is what makes the study extendable**: a new
year's papers are coded without recoding or repricing the 8,674 already done.

Coded: **ML 3,598** papers (2026-11-27, across four runs), **NLP 5,076**. All 17,348 responses valid.

### Merge — `build_codes.py`

A field both passes agree on is taken as agreed. Where they differ on **level, type or span** the
row is flagged and the agreed value left **empty**: no tie is broken automatically and nothing is
invented. Each `--pass-*` takes several runs, so a family coded over several runs is rebuilt from
all of them at once rather than appended to in place.

A-B agreement is close across families, which is the comparability the NLP venues were added for:

| | level | type | span | in_scope | topics | confidence |
| --- | --- | --- | --- | --- | --- | --- |
| ML | 95.7% | 95.7% | 92.9% | 85.9% | 76.2% | 67.9% |
| NLP | 95.0% | 95.8% | 92.9% | 85.4% | 79.4% | 68.1% |

`confidence` and `topics` agree poorly. Treat them as soft: topics are multi-label, and a
confidence is the model's own report about itself.

### Third pass — `adjudicate.py`

Only the `in`/`uncertain` papers whose passes differ on level, type or span: **ML 464, NLP 645**.
Prompt 4 as §7 defines it — §6 word for word, the paper, and both passes' objects. Only the
disputed fields are taken from the answer; every agreed field keeps its agreed value. `in_scope` is
not disputed here, so the prompt copies it rather than re-deciding it.

`merge` writes `final_level`, `final_type`, `final_span`, `adjudicated` and `adjudication_notes`.
These are filled for **every** `in` and `uncertain` paper — 0 nulls, asserted by `check_coding.py`.

The `out` group — both passes said out of scope — is **not** adjudicated and never analysed. Note
that its rows still carry `final_*` wherever the two passes happened to agree, so a non-null
`final_level` does not mean a paper is in scope; filter on `scope_group` first.

### Validation — `check_coding.py`

**31 invariants**, re-runnable after any rebuild, into `data/db/checks_coding.json`: coverage (the
coded papers are *exactly* the CORE+PARTIAL matches of that family), both passes coded every paper
once, the third pass covers every dispute, `final_*` filled for the right rows and no others, every
paper id real and unique, families disjoint, `codes_all` exactly their concatenation, **one prompt
hash across both families**, and every request answered with an HTTP 200.

Run it after every change to stage 3. It is what catches a half-added year.

**On a fresh clone it reports 27 of 31**, and that is expected. Check 7 compares each run's
requests against its saved responses, and the four largest `requests.jsonl` files are git-ignored
(73-105 MB each, over GitHub's file limit). A missing input is not a violated invariant;
`repro verify` says so before it runs. To check those four, rebuild the request files first — no
model requests, and they come out identical because they are a function of the screening table and
the prompt whose sha256 is in each run's `config.json`:

```bash
python scripts/coding.py prepare --run coding_passA --pass A --set core_partial \
    --model gpt-5.6-luna --effort medium --prompt code_ml_v2.txt
# and coding_passB (--same-as coding_passA), coding_nlp_A, coding_nlp_B (--papers/--screening _nlp)
```

Note that `check_coding.py` rewrites `data/db/checks_coding.json`, which is committed, so running
it on a clone leaves that one file modified.

## 7. Stage 4 — the human agreement study

`sample_agreement.py` draws §8's design: 160 papers stratified by `final_level`, 40 OUT (half
borderline), plus 20 calibration papers, all from one seed (20261128) so the draw is auditable. It
then builds five blind panels — one HTML file each, same 200 papers in a different random order,
title and abstract only, answers kept in the browser's localStorage.

The panels are blind **by construction**: their payload carries `paper_id`, title, abstract, venue,
year and track and nothing else. They are not committed (they embed abstracts); the sample and the
key are.

**This stage is waiting on its five annotators.** The kappas of §8 are not built, and there is no
script for them yet. Until they exist, the agreement between the model's codes and a person's is
unmeasured — the largest open question in the study.

## 8. Stage 5 — analysis and figures

`analyze.py --family ml|nlp --set core|core_partial` computes **A–I** into
`data/db/analysis/<family>_<set>/`:

| | |
| --- | --- |
| A | growth: safety papers as a share of accepted papers, per venue and year |
| B | where the effort goes: share at each level, per year |
| C | level against test: level × span, and the single-prompt share at the higher levels |
| D | attack, defense or evaluation at each level, and attacks per defense |
| E | topics rising and falling, 2024→2026 |
| F | the move from chat models to agents |
| G | who causes the failure, over time |
| H | NLP against ML venues |
| I | where defenses act |

Four runs cover both families × both label sets. The directory carries the label set because §9
wants CORE as the headline **and** CORE+PARTIAL as a robustness check; with one directory the
second run overwrote the first and nothing said which had produced it.

Every share carries a **95% Wilson interval**. Every trend is reported **twice** — on the papers
both passes called in scope (`__in`), and on those plus the `uncertain` group (`__in_uncertain`) —
and every partition table is checked to sum to 100%. **2026 is partial** and is marked in every
output; it is not a finished trend.

`plot_trends.py` draws nine figures, ML and NLP side by side, as PNG and PDF, plus `trends.pdf`
with each plot above the table it came from. Colours are fixed per category across figures and each
series also carries its own marker shape, so the figures survive being printed in grey or read by a
colourblind reader. PDFs are written **without a creation timestamp**, so re-running produces no
diff unless a number changed.

`build_results_md.py` writes `results_coding.md` by reading the committed tables at run time, so
the write-up cannot drift from them.

**H is not run.** Which tracks it uses (the Findings papers are a large part of the NLP family) and
which scope population is the headline are open decisions, recorded in `decisions.md`. The script
reports H as blocked rather than picking.

## 9. Reproducing it

### Setup

```bash
git clone <this repository> && cd Conversational-AI-Safety-A-Survey/venues-study
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m repro selftest                  # 24 checks, all should pass
python -m repro status                    # what is on disk
```

Python 3.12 (needs `tomllib`, so 3.11+).

**One unresolved pin:** `requirements.txt` asks for `anthropic>=2.13`; the working environment has
`0.111.0`. Nothing in the committed pipeline exercises it — `anthropic` is only needed by
`screen.py --backend anthropic`, which no committed run used, and `screen.py` imports it lazily
inside that code path. Settle it deliberately rather than by guessing which number is right.

There are three tiers: what reproduces exactly, what costs money and will not match, and what
cannot be reproduced at all.

### Tier 1 — free, offline, exact

Everything from the committed tables and saved responses onwards: the analyses, the figures and
the write-up. No model requests, no network.

```bash
python -m repro run --stage 5 --all --confirm
python -m repro verify
```

This reproduces exactly, because every raw model response is committed under `runs/`. The
screening and coding tables can be rebuilt from those saved responses without sending anything —
the main reason the run directories are in the repository. `results_coding.md` carries its
generation date; `--date YYYY-MM-DD` pins it.

### Tier 2 — needs a model endpoint, and costs money

Re-running the screening or coding **passes**. Needs an OpenAI-compatible endpoint exported as
`LLM_BASE_URL` and `LLM_API_KEY`, and `python scripts/check_endpoint.py` passing first.

```bash
python -m repro plan --only coding.ml      # prints the recipe; runs nothing
```

`repro run` will not start these.

**Expect different labels.** `temperature 0` is not applied, because current models reject the
parameter, so a re-run is **not** bit-reproducible. The honest check is whether the aggregate
shares and the A-B agreement land within their intervals, not whether individual labels match;
the published agreement figures (level ~95%, `confidence` ~68%) are the yardstick for how much
label-level variation is normal.

For scale, from `runs/LOG.md`: the two ML coding passes were 6,931 calls, 32.75M input tokens
(93% cached) and 4.04M output. The NLP family was about 1.5× that.

### Tier 3 — cannot be reproduced exactly

Stage 1. `data/raw/` is git-ignored, so the downloads must be re-run, and they fetch live sites
that change: papers get withdrawn, abstracts get edited, the Anthology is rebuilt daily. A
re-download will not give you the 70,897 papers of 2026-11-24.

What is pinned: `data/raw/pmlr/SHA256SUMS` (the ICML bibliographies — `download_pmlr.py` reports
rather than overwrites a volume whose bytes changed), `MANIFEST.jsonl` per source (URL, date,
size, sha256), and `DOWNLOADED_AT` (when the study first collected that source; `build_icml.py`
stamps it on every ICML row as `collected_on`, so a later top-up must not move it).

Treat the committed `papers.parquet` as the study's record of the literature at its collection
date. If you need a fresh database, build it as a new snapshot and compare, rather than
overwriting.

### Checking what you have

```bash
python -m repro status              # per step: built, stale, missing, or needs a person
python -m repro verify              # the coding invariants + the committed check files
python -m repro provenance          # versions, prompt hashes, table digests, every run's config
```

`status` distinguishes **`stale`** (an input's content changed since the step last ran here —
trustworthy) from **`stale?`** (only a modification-time hint, which in a fresh git checkout means
nothing, since every file gets the checkout time). `repro run` ignores `stale?` by default: it will
not rebuild a committed table on a clock comparison. Force one with `--only <step>`.

On a fresh clone, all of stage 1 reads as not built. That is correct — `data/raw/` and
`data/interim/` are git-ignored, while `data/db/` is committed.

### Credentials

| Variable | For | Access |
| --- | --- | --- |
| `LLM_BASE_URL`, `LLM_API_KEY` | screening, coding, adjudication | an OpenAI-compatible endpoint |
| `OPENREVIEW_USERNAME`, `OPENREVIEW_PASSWORD` | TMLR download | **read-only**: `get_*` calls only |

None is stored in the repository, and none is needed for tier 1. The OpenReview client in
`scripts/download_tmlr_openreview.py` is a read-only wrapper by construction — use it for every
OpenReview call rather than building a client yourself.

### If a rebuild disagrees with the committed numbers

In rough order of likelihood:

1. **A run is missing from the config.** `[runs.<family>]` in `config/scope.toml` lists the runs
   each table is built from. A table rebuilt without one of them is smaller, with no error.
   Compare `python -m repro scope` against the directories in `runs/`.
2. **The label set or population is different.** Every analysis exists four times (ML/NLP ×
   CORE/CORE+PARTIAL) and every trend twice (`__in`, `__in_uncertain`). Check you are reading the
   same file. CORE and population `in` is the headline.
3. **You compared against a partial year.** 2026 is incomplete and marked in every output.
4. **A prompt changed.** `python -m repro provenance` prints every prompt's sha256; `code_ml_v2`
   must be `4c2bb4a4…` and `adjudicate_ml_v1` `b56f937c…`. `check_coding.py` fails if the runs
   disagree with each other.
5. **You re-ran a model pass.** See tier 2: that is expected to differ.

### Licensing, before you share anything

Abstracts belong to their authors and venues, and licences differ by venue and year. This
repository is meant to stay private to the study team. **Before any public release, share paper
IDs and our codes only** (instructions §11). That is why the blind annotation panels, which embed
abstracts, are git-ignored while the sample and the key are committed.

## 10. Open items

Carried from `README.md`, `decisions.md` and the run log — none of these is a bug in the code:

1. **The agreement study has no annotators yet** (stage 4), so model-vs-human agreement is
   unmeasured. §8's kappas have no script.
2. **CORE recall is 96.1%, under the 97% target**, and ML 2020–2023 recall is unmeasured.
   The 4 CORE papers the audit turned up still need a person.
3. **200 keyword matches are unscreened** (60 ML, 140 NLP) — failed requests, under the stop rule.
4. **Analysis H is not run**: an open design decision, not a missing script.
5. **The freeze date is not set.** `config/scope.toml` has `freeze_date = ""`.
6. **Four reviewer sheets are waiting on a person**: the 50-row coding pilot and three 50-paper
   scope sheets.
7. **The 134 late ML papers are in scope far less often** than the first 3,464 (62% vs 82% `yes`).
   They are mostly older years; whether that is the explanation or a screening artefact is worth a
   look before they enter the trends.
8. `requirements.txt` asks for `anthropic>=2.13`; the working environment has `0.111.0`. Nothing
   in the committed pipeline uses it. See section 9.

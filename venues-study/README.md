# Conversational AI safety at ML and NLP venues, 2020-2026

A coding study of how conversational-AI-safety research is published. Every accepted paper at
nine venues is collected, screened for relevance, and coded twice on five dimensions.

- **ML venues** — NeurIPS, ICML, ICLR (2020-2026), JMLR (2020-2026), TMLR (2022-2026): **70,897 papers**
- **NLP venues** — ACL, EMNLP, NAACL, EACL (2020-2026), from the ACL Anthology: **37,525 papers**
- **8,674 papers coded** twice and adjudicated; **9 figures** and a write-up built from the tables

The study's rules are [INSTRUCTIONS_ML.md](INSTRUCTIONS_ML.md), the authority for every decision.
The NLP venues are outside its own scope (§2 — a parallel study covers them) and are kept in
separate tables, screened and coded with the same frozen rules so the two stay comparable.

## How this relates to the paper

The paper reports a slightly later state of the data than the tables here, and uses four levels instead of five.

| | Tables in this folder | Paper |
| --- | --- | --- |
| Keyword matches screened | 44,704 | 44,904 |
| Papers coded | 8,674 | 8,709 |
| Papers included | 5,715 | 5,739 |
| Levels | utterance, interaction, trajectory, relationship, agency | utterance, dialogue, multi-session, agency |

The last 200 keyword matches were screened after these tables were built. Dialogue is interaction and
trajectory together, and multi-session is the new name for relationship. The prompts, codebook and column
values keep the original names. The paper's counts are in [paper_counts/](paper_counts/). The figures
in `data/db/figures/` and the numbers in `results_coding.md` come from the tables here, so they are a little
lower than the paper's.

## Quick start

```bash
pip install -r requirements.txt

python -m repro status        # what is built, what is stale
python -m repro verify        # the committed checks
```

The analyses, figures and write-up rebuild from the committed tables — no model requests and no
network. The analysis tables and figures come out identical; `results_coding.md` differs only by
its generation date (`--date` pins it):

```bash
python -m repro run --stage 5 --all --confirm
```

Other commands:

```bash
python -m repro plan --stage 3                      # a stage's commands, in order; runs nothing
python -m repro extend --venue iclr --year 2027     # checklist for new proceedings
python -m repro scope                               # the venue-years in scope
python -m repro provenance                          # versions, prompt hashes, table digests
```

`repro run` only runs the local, free, deterministic steps. Screening, coding and adjudication
cost money and need a person watching the stop rule, so `plan` prints their recipe instead.

| Read next | For |
| --- | --- |
| [docs/PIPELINE.md](docs/PIPELINE.md) | the five stages, what is frozen, what reproduces, open items |
| [docs/EXTENDING.md](docs/EXTENDING.md) | adding ICLR 2027, NAACL 2027 or a new venue |
| [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md) | every table and every coded value |

## Status

| Stage | Done | Outstanding |
| --- | --- | --- |
| 1. Database | 70,897 ML + 37,525 NLP papers with abstracts | freeze date not set; 2 ML and 614 NLP abstracts missing |
| 2. Screening | ML CORE 3,086 / PARTIAL 516 / OUT 22,234. NLP CORE 4,439 / 654 / 15,775 | 200 keyword matches unscreened in these tables (60 ML, 140 NLP), since screened for the paper; CORE recall 96.1%, under the 97% target; ML 2020-2023 recall unmeasured |
| 3. Coding | 8,674 papers coded twice + a third pass on every level/type/span disagreement. **31 of 31 invariants pass** (27 on a fresh clone — 4 need the git-ignored request files rebuilt; `repro verify` explains) | the pilot sheet and three scope sheets await a reviewer |
| 4. Human agreement | For the paper, three annotators labeled a separate sample of 100 included papers (results are in its Supplementary Information). The larger study planned here: 200-paper sample drawn, five blind panels built (seed 20261128) | **waiting on the five annotators**; §8's kappas have no script yet |
| 5. Analyses | A-G and I for both families × both label sets; 9 figures; `results_coding.md` | **H (NLP vs ML) not run** — an open design decision, see `decisions.md` |

In-scope CORE share of accepted papers in 2026 (a partial year): **ML 6.10%, NLP 15.05%.**

Results: [`results_coding.md`](results_coding.md) · figures in [`data/db/figures/`](data/db/figures/)
(`trends.pdf` has each plot above its table) · counts vs official: [`counts.csv`](counts.csv).

## Layout

```
repro/              the pipeline: scope, the step DAG, state, provenance - `python -m repro`
config/scope.toml   which venues, which years, which runs built which table
docs/               PIPELINE.md, EXTENDING.md, DATA_DICTIONARY.md
scripts/            every step; _common.py holds the shared helpers
data/raw/           untouched downloads (git-ignored; manifests and checksums committed)
data/interim/       per-source tables (git-ignored, rebuilt by scripts)
data/db/            the papers, screening and codes tables, analyses, figures, checks
prompts/ schemas/   the frozen screening and coding prompts, and their validators
runs/               one directory per model run: requests, raw responses, config. LOG.md
paper_counts/       the counts reported in the paper
annotation/         the human agreement study: the sample, the key, the blind panels
decisions.md        every judgment call
```

Table schemas and the meaning of every coded value are in
[docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).

## Sources

| Venue | Source |
| --- | --- |
| NeurIPS, ICLR | each conference's virtual-site export; NeurIPS 2021 D&B from its own proceedings site; 2026 abstracts from each paper's page, or OpenReview for the rest |
| ICML | PMLR volume bibliographies v119-v306 (`download_pmlr.py`, checked against `SHA256SUMS`); position track from icml.cc |
| JMLR | jmlr.org volume index and abstract pages |
| TMLR | OpenReview API, read-only with the owner's account; OpenAlex as fallback |
| ACL, EMNLP, NAACL, EACL | ACL Anthology XML collections, its canonical bulk source, with abstracts |

## Licensing

Abstracts belong to their authors and venues; licences differ by venue and year. This repository
is meant to stay private to the study team. **Before any public release, share paper IDs and our
codes only** (INSTRUCTIONS §11).

# Adding the next proceedings

When ICLR 2027 or NAACL 2027 is published, this is how its papers enter the study without
disturbing the numbers already published.

Start with:

```bash
python -m repro extend --venue iclr --year 2027
```

It prints the checklist and the commands, generated from the current config. This document
explains *why* each step is there, and what goes wrong if it is skipped.

---

## The one rule

**Screening and coding only ever add papers.** They never recode, reprice or relabel a paper that
is already in a committed table. Everything below follows from that:

- `coding.py prepare --exclude-coded` skips every paper already coded.
- `screen.py` and `build_screening.py` fill gaps; a rescreen run never overwrites a label.
- A new year gets **new run names**. You never append to a committed run directory.

A rebuild that recoded the existing 8,674 papers would cost real money, would produce slightly
different labels (the model is not deterministic), and would silently change every published number.

## Step 1 — declare the year

Everything about scope lives in [`config/scope.toml`](../config/scope.toml). It used to live in
eight scripts at once; now it is one file, and `python -m repro selftest` pins it to the values that
built the committed tables.

For ICLR 2027 you raise two numbers:

```toml
[study]
last_year = 2027
partial_years = [2027]      # while its proceedings are incomplete

[[venues]]
key = "iclr"
last_year = 2027
```

Then, in the same commit:

- **`repro/selftest.py`** — update `FROZEN` to the new values. The selftest exists to make a scope
  change deliberate and reviewable; if you change the config without it, the selftest fails, which
  is the point.
- **`decisions.md`** — what was added, when, on whose decision.
- **`official_counts.csv`** — the official accepted-paper count for the new venue-year per track,
  with the URL it came from. Without it `counts.csv` reads `no official number yet`, which is a
  missing check, not agreement.

Check your edit before running anything:

```bash
python -m repro scope          # the years, and any venue with no volume number
python -m repro selftest       # will fail until FROZEN is updated — read what it says
```

To try a scope without editing the committed file, point `REPRO_SCOPE` at a copy:

```bash
REPRO_SCOPE=/tmp/scope_2027.toml python -m repro scope
```

### Things that cannot be derived

| Venue | What you must look up | Where |
| --- | --- | --- |
| ICML | the year's **PMLR volume number** | proceedings.mlr.press |
| JMLR | the year's **volume number** (21 = 2020, one per year) | jmlr.org |
| any | the **official accepted count**, per track | the venue's own site |

`repro scope` prints `NO VOLUME for <year>` and `download_pmlr.py` refuses to guess. A year with no
volume is **skipped silently by the build** — which is exactly the sort of quiet gap this flags.

### Venues that skip years

NAACL and EACL do not run every year, so they carry a `not_held` list. If NAACL runs in 2027,
raise its `last_year` to 2027 and leave `not_held = [2020, 2023, 2026]` alone. If a venue you
expected does **not** run, add that year to `not_held`; the Anthology downloader will record the
404 in `data/raw/acl_anthology/MISSING` either way, and a missing collection is never an error.

## Step 2 — collect and build

ML family:

```bash
python scripts/download_virtual.py                        # picks up the new year from the config
python scripts/fetch_virtual_abstracts.py iclr 2027       # if the export carries no abstracts
python scripts/download_pmlr.py                           # ICML: needs the new volume in the config
python scripts/download_jmlr.py
python scripts/download_tmlr_openreview.py
python scripts/build_conferences.py && python scripts/build_icml.py && python scripts/build_journals.py
python scripts/build_database.py
```

NLP family:

```bash
python scripts/download_acl_anthology.py
python scripts/build_nlp.py
```

Then read `counts.csv` (or `counts_nlp.csv`) **before going on**. If our count and the official
count disagree by more than 1% the row is flagged, and a screening run over a wrong paper set is
money spent on the wrong papers.

A newly published venue-year is often incomplete for weeks. That is what `partial_years` is for:
keep the year there until its proceedings close, so every analysis marks it and nobody reads it as
a finished trend.

## Step 3 — prefilter and screen

```bash
python scripts/prefilter.py                               # or --papers data/db/papers_nlp.parquet --prefix prefilter_nlp
python scripts/screen.py prepare --run screen_ml_2027 --set matches \
    --backend openai --model <model id> --prompt screen_ml_v1b.txt
python scripts/check_endpoint.py                          # before spending anything
python scripts/screen.py run      --run screen_ml_2027 --confirm
python scripts/screen.py validate --run screen_ml_2027
python scripts/screen.py retry    --run screen_ml_2027    # at most once
python scripts/screen.py run      --run screen_ml_2027 --confirm
python scripts/screen.py validate --run screen_ml_2027
```

Use the **frozen prompt** `screen_ml_v1b.txt`. A new prompt would make the new year's labels
incomparable with the old ones, which is the one thing this design is built to prevent.

`prepare` writes the requests and sends nothing, so you can inspect `runs/<run>/requests.jsonl`
and `config.json` first. `validate` enforces the 2% stop rule.

Then add the run to the config and rebuild:

```toml
[runs.ml]
screening = [ ...the seven existing..., "screen_ml_2027" ]
```

```bash
python scripts/build_screening.py        # default run list now comes from the config
```

**If you skip the config edit, the rebuild silently drops your new run.** That is not
hypothetical: before this was declared in the config, `build_screening.py`'s built-in default
named only four of the seven ML runs, so running it with no arguments rebuilt the table without
any paper screened for 2020–2023 — 4,229 papers short, with no error.

## Step 4 — code the new papers

```bash
python scripts/coding.py prepare --run coding_ml_2027_A --pass A --set core_partial \
    --model <model id> --effort medium --prompt code_ml_v2.txt --exclude-coded
python scripts/coding.py prepare --run coding_ml_2027_B --pass B --set core_partial \
    --model <model id> --effort medium --prompt code_ml_v2.txt --same-as coding_ml_2027_A --exclude-coded
```

`--exclude-coded` is what keeps this cheap: only the papers screening newly called CORE or PARTIAL
are sent. For the NLP family add `--papers data/db/papers_nlp.parquet --screening
data/db/screening_nlp.parquet`.

Then, per pass: `run --confirm` → `validate` → `retry` → `run --confirm` → `validate` → `cost`.

Merge, adjudicate, and re-check:

```toml
[runs.ml]
coding_a = ["coding_passA", "coding_ml_new_A", "coding_ml_2027_A"]
coding_b = ["coding_passB", "coding_ml_new_B", "coding_ml_2027_B"]
adjudication = ["adjudicate_v1", "adjudicate_ml_v2", "adjudicate_ml_2027"]
```

```bash
python scripts/build_codes.py --pass-a coding_passA,coding_ml_new_A,coding_ml_2027_A \
                              --pass-b coding_passB,coding_ml_new_B,coding_ml_2027_B

python scripts/adjudicate.py prepare --run adjudicate_ml_2027 --codes data/db/codes.parquet \
    --model <model id> --effort medium --exclude-run adjudicate_v1,adjudicate_ml_v2
python scripts/coding.py run      --run adjudicate_ml_2027 --confirm
python scripts/coding.py validate --run adjudicate_ml_2027
python scripts/adjudicate.py merge --run adjudicate_ml_2027 --codes data/db/codes.parquet

python scripts/build_codes_all.py
python scripts/check_coding.py            # 31 of 31, or 27 if the large request files are absent
```

Two things to note:

- `build_codes.py` **rebuilds** the codes table from all the runs it is given rather than appending.
  So the table stays a function of the runs, not of the order you ran things in — but it also means
  `final_level`/`final_type`/`final_span` are empty until the third pass is merged back. That is
  expected; `--exclude-run` stops the third pass re-sending papers an earlier one already settled.
- Use the frozen `adjudicate_ml_v1.txt`. `check_coding.py` asserts that every coding run of both
  families shares one prompt hash and every third pass another, so a new prompt fails the checks.

## Step 5 — analyses and plots

```bash
python scripts/recall_audit.py
python scripts/analyze.py --family ml  --set core
python scripts/analyze.py --family ml  --set core_partial
python scripts/analyze.py --family nlp --set core
python scripts/analyze.py --family nlp --set core_partial
python scripts/plot_trends.py
python scripts/build_results_md.py
```

Or just `python -m repro run --stage 5 --all --confirm`, which does all of it in order.

The figures and tables pick the new year up automatically; nothing in the plotting code names a
year. Check that the new year appears marked as partial.

**Do not re-run `sample_agreement.py`.** It would redraw the 200-paper sample and invalidate any
panel already sent to an annotator. Extending the sample to new years is a design decision for
§8, not a rerun.

## Step 6 — finish the paperwork

- `runs/LOG.md` — a row per run: date, step, script, model and prompt, inputs, outputs, notes.
  `repro run` prints a row to paste.
- `decisions.md` — every judgment call.
- `python -m repro provenance --out <file>` — versions, prompt hashes and table digests, so the new
  numbers can be tied to a state of the repository.
- `python -m repro verify` and `python -m repro selftest` — both green before you commit.
- Commit the large tables (`data/db/papers*`, `codes*`) at a milestone, as `CLAUDE.md` asks.

## Adding a whole new venue

Add a `[[venues]]` block. If its papers come from a source already supported (`virtual`, `pmlr`,
`jmlr`, `openreview`, `anthology`) the existing scripts handle it. A genuinely new source needs a
new `download_*.py` and a new builder producing the schema in
[DATA_DICTIONARY.md](DATA_DICTIONARY.md), plus a step in `repro/pipeline.py`.

Decide first which **family** it belongs to, and whether it belongs in an existing table or its own.
The instructions doc's §2 scope is the authority, and the reason the NLP venues live in separate
tables is that putting them in the ML tables would have changed published ML numbers. Prefer a new
family over disturbing an old one.

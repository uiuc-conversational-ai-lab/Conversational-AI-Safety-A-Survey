# Literature analysis: 2020–2026

This repository accompanies *Alignment and safety of conversational AI*. Our analysis covers nine NLP and ML venues. The final reported results use 108,422 collected records, 44,904 keyword matches, 8,709 coded papers and 5,739 included papers. The collection snapshot is 24–26 November 2026; 2026 is incomplete.

## Reproduce the reported results

Use Python 3.11 or 3.12:

```bash
python -m pip install -r requirements.txt
python -m repro verify
python -m repro run
```

The first command installs dependencies; the two analysis commands are offline and do not send model requests. Verification checks the original screening and coding records, the final aggregate tables, consistency across tables, the archived prompt hashes and the human-validation results. `run` additionally generates data-equivalent plots under `build/`. The supplied paper figure is in `../figures/`; the regenerated plots use the same data but not the exact original styling.

| Artifact | Coverage |
|---|---|
| `paper_counts/` | final aggregate tables (5,739 included) |
| `data/` | original categorical screening/coding records (5,715 included) |
| `annotation/` | 100-paper independent human annotation and reproducible scoring |
| `prompts/`, `schemas/`, `run_configs/` | original instructions, schemas and configuration provenance |
| `scripts/`, `config/` | collection, screening and coding implementations for controlled future runs |

The supplied archive did not contain the follow-up batch's individual results (200 screened, 35 coded, 24 included). This release does not fabricate those records. Verification reconciles the final aggregates with the original counts and writes their differences as aggregate tables. See [Pipeline](docs/PIPELINE.md) for the exact distinction.

Read [Pipeline](docs/PIPELINE.md), [Data dictionary](docs/DATA_DICTIONARY.md), [Extending](docs/EXTENDING.md) and [Human validation](annotation/README.md). Commands such as `python -m repro extend --venue iclr --year 2027` give a plan, not an automatic paid run. Original collection and model scripts are provided for reference and controlled extension; public snapshot reproduction does not require their external services or private input tables.

Public exports contain paper identifiers and categorical decisions, not full abstracts, evidence quotations, private review sheets, raw model requests, credentials or internal manuscript drafts. The reading list and bibliography link to the original publications.

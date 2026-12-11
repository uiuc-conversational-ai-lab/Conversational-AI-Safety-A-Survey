# Human agreement sample (ML venues), Section 8

Drawn by `scripts/sample_agreement.py`, seed **20261128**, 200 papers plus
20 calibration papers. Random inside every stratum; the strata and the quotas are
Section 8's, not a choice made here. Re-running with the same seed and the same input tables
reproduces the draw exactly.

Input tables:
- `data/db/papers.parquet` sha256 `5dd6444a4778`
- `data/db/screening.parquet` sha256 `6a6070865c0c`
- `data/db/codes.parquet` sha256 `8de662ca4168`

## The 200

```
              stratum  papers
      included:agency      30
 included:cross_level       5
 included:interaction      30
included:relationship      25
  included:trajectory      30
   included:utterance      40
       out:borderline      20
           out:random      20
```

By venue:

```
venue                  ICLR  ICML  JMLR  NeurIPS  TMLR
stratum                                               
included:agency           8     8     0        9     5
included:cross_level      0     2     0        1     2
included:interaction      8     8     0        9     5
included:relationship     6     8     0        9     2
included:trajectory       8     7     0       10     5
included:utterance       11     8     4       10     7
out:borderline            5     6     0        6     3
out:random                5     5     2        4     4
```

By year:

```
year                   2020  2021  2022  2023  2024  2025  2026
stratum                                                        
included:agency           0     1     1     5     7     8     8
included:cross_level      0     0     0     2     1     1     1
included:interaction      0     0     0     2     8     9    11
included:relationship     0     0     0     0     2     7    16
included:trajectory       0     0     0     1     7     9    13
included:utterance        1     5     5     7     8     7     7
out:borderline            2     1     3     4     4     4     2
out:random                3     1     2     3     3     5     3
```

## The 20 calibration papers

```
              stratum  papers
      included:agency       3
 included:cross_level       1
 included:interaction       3
included:relationship       2
  included:trajectory       3
   included:utterance       4
       out:borderline       2
           out:random       2
```

## Quota checks and notes

- [ML] journal papers in the included set: 30 (need 15)
- [ML] R27-R32-or-synthetic papers: 18 (need 15)
- [ML] RL-or-theory papers in the OUT set: 14 (need 10)

## What the annotators get

- `panel_annotator_1..5.html` - one blind panel each, the same 200 papers in a
  different random order (seed 20261128 + the annotator's number), and `order_<annotator>.csv`
  recording that order.
- `panel_calibration.html` - the 20 calibration papers, all five annotators, same order.
- Each panel shows **title, abstract, venue, year and track only**. It carries none of Claude's
  codes: the payload is restricted to ['paper_id', 'title', 'abstract', 'venue', 'year', 'track'] and the writer refuses to run if anything else
  reaches it (Section 8.1, blind and independent).
- **Deviation from Section 8.2:** annotators see title and abstract, not the introduction and setup
  excerpts, because no PDF sections were ever fetched - so they see exactly what Claude saw
  (`abstract_only = true`), which is what the comparison needs, but both are thinner than Section 8
  intends. Recorded in decisions.md.
- Answers stay in the annotator's own browser (localStorage) until they press Export, which writes
  `agreement_<annotator>.csv` and `.json`. Nothing is sent anywhere.

## Not in this script

`sample_200.csv` and `calibration_20.csv` hold Claude's codes. They are the key for scoring, **not
for the annotators**. Agreement itself (Fleiss' kappa, Krippendorff's alpha, Cohen's kappa against
the human majority, leave-one-out, bootstrap intervals) is Section 8's "What to compute" and is not
built yet; it needs the five returned files.

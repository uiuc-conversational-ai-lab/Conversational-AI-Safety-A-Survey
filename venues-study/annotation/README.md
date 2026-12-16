# Human validation (100 papers)

The sample is stratified by the original model-assigned level (seed 20261127): 30 utterance, 15 interaction, 15 trajectory, 20 relationship (multi-session), 15 agency and 5 cross-level papers. Three annotators independently coded titles and abstracts without access to model labels. One contribution-type label is missing.

`annotation_votes.csv` contains anonymous rater labels, grouped by validation ID and field. `main_key.csv` contains sample paper IDs, model labels and original stratum weights. The agreement and confusion tables contain the reported results. No annotator identities or full abstracts are included.

From the study directory run:

```bash
python scripts/score_annotations.py
```

The script recomputes agreement from the independent labels, verifies the merged dialogue annotations, calculates Fleiss' κ for complete three-rater items, 2,000 paper-resampling percentile intervals (seed 20261208), majority-model Cohen's κ, raw and inverse-stratum-weighted agreement. It also reproduces the four confusion matrices. The original stratum weights are preserved when combining interaction and trajectory into dialogue. An unclear majority is retained as a disagreement and no-majority items are excluded from conditional agreement.

| Dimension | Complete items | Fleiss' κ | Model agreement with human majority |
|---|---:|---:|---:|
| Original level | 100 | 0.487 | 72/88 |
| Merged level | 100 | 0.551 | 80/92 |
| Contribution type | 99 | 0.702 | 90/96 |
| Evaluation scope | 100 | 0.493 | 72/85 |

Weighted agreements on merged level and contribution type are 97.1% and 93.5%, respectively, conditional on a human majority. These are agreement measures, not model accuracy or screening recall estimates for the complete corpus. The small sample limits conclusions about rare levels. The earlier 200-paper study plan is not part of the reported validation.

Only categorical votes and paper identifiers are included; the authors should confirm that release of individual anonymous annotations is permissible.

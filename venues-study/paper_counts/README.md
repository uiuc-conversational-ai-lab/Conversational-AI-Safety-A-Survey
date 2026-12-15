# Counts used in the paper

These are the numbers behind the research trends figure and the coverage section.

| File | Contents |
| --- | --- |
| `growth.csv` | collected and included papers per year, for the ML and NLP venues |
| `level_trends.csv` | included papers by level and year |
| `contribution.csv` | included papers by main contribution |
| `contribution_by_level.csv` | main contribution by level |
| `evaluation_scope.csv` | level by evaluation scope |

They cover 5,739 included papers. `data/db/codes_all.parquet` gives 5,715, because it was built before we
screened the last 200 keyword matches. That batch added 35 coded papers, 24 of them included. The
per-paper codes for those 35 are not in this folder yet.

Two names differ from the coding tables. `dialogue` is the `interaction` and `trajectory` codes together,
and `multi_session` is what the codebook calls `relationship`. The coding rules did not change.

`python scripts/compare_paper_counts.py` shows where the 24 papers fall.

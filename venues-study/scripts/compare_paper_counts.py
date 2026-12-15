"""Compare the committed coding table with the counts reported in the paper.

The paper merges the interaction and trajectory codes into "dialogue" and calls the
relationship code "multi-session". It also includes 24 papers from a later screening
batch that is not in data/db/codes_all.parquet.

Usage: python scripts/compare_paper_counts.py
"""
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
MERGE = {"interaction": "dialogue", "trajectory": "dialogue", "relationship": "multi_session"}

codes = pd.read_parquet(ROOT / "data/db/codes_all.parquet")
inc = codes[(codes["label"] == "CORE") & (codes["scope_group"] == "in")].copy()
inc["level4"] = inc["final_level"].replace(MERGE)

paper = pd.read_csv(ROOT / "paper_counts/level_trends.csv").set_index(["family", "year"])
table = inc.groupby(["family", "year", "level4"]).size().unstack(fill_value=0)
table = table.reindex(index=paper.index, columns=paper.columns, fill_value=0)

print(f"committed table: {len(codes):,} coded, {len(inc):,} included")
print(f"paper:           {paper.values.sum():,} included")
print("\npaper minus committed table:")
print((paper - table).to_string())

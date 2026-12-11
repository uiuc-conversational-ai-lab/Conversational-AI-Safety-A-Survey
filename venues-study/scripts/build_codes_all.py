"""Step 3, last step: one family-tagged table over both venue families.

The two families are coded separately, with the same frozen prompt (code_ml_v2) and the same schema, into
two tables, so that every ML number in this study stays exactly what it was before the NLP venues were
added (README, Section 2). The analyses that compare the families need them in one frame, which is all
this script does: concatenate, tag each row with its `family`, and carry venue, year, track and the
screening label across from that family's own tables.

Nothing is recoded, re-merged or re-adjudicated here, and no value is changed.

Input : data/db/codes.parquet      + papers.parquet      + screening.parquet       family ML
        data/db/codes_nlp.parquet  + papers_nlp.parquet  + screening_nlp.parquet   family NLP
Output: data/db/codes_all.parquet        one row per coded paper, every coding column plus
                                         family, venue, year, track, label
        data/db/codes_all_summary.csv    rows per family, year and scope_group

It stops rather than lose or double-count a paper: a paper_id missing from its own papers or screening
table, a paper_id in both families, a duplicate paper_id, or a column present in one table and not the
other is a fatal error, not a null.

Usage: python scripts/build_codes_all.py [--out data/db/codes_all.parquet]
"""
import pathlib, sys
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
FAMILIES = {
    "ML":  ("data/db/codes.parquet",     "data/db/papers.parquet",     "data/db/screening.parquet"),
    "NLP": ("data/db/codes_nlp.parquet", "data/db/papers_nlp.parquet", "data/db/screening_nlp.parquet"),
}


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def load(family, codes_p, papers_p, screen_p):
    for p in (codes_p, papers_p, screen_p):
        if not (ROOT / p).exists():
            sys.exit(f"{family}: {p} does not exist yet. Code and merge that family first.")
    codes = pd.read_parquet(ROOT / codes_p)
    if codes.paper_id.duplicated().any():
        dup = codes.paper_id[codes.paper_id.duplicated()].tolist()[:5]
        sys.exit(f"{family}: duplicate paper_ids in {codes_p} (e.g. {dup})")

    papers = pd.read_parquet(ROOT / papers_p, columns=["paper_id", "venue", "year", "track"])
    out = codes.merge(papers, on="paper_id", how="left")
    if out.venue.isna().any():
        miss = out.paper_id[out.venue.isna()].tolist()[:5]
        sys.exit(f"{family}: {int(out.venue.isna().sum())} coded paper_ids are not in {papers_p} "
                 f"(e.g. {miss})")

    scr = pd.read_parquet(ROOT / screen_p, columns=["paper_id", "label"]).drop_duplicates("paper_id")
    out = out.merge(scr, on="paper_id", how="left")
    if out.label.isna().any():
        miss = out.paper_id[out.label.isna()].tolist()[:5]
        sys.exit(f"{family}: {int(out.label.isna().sum())} coded paper_ids have no screening label "
                 f"in {screen_p} (e.g. {miss})")

    out.insert(1, "family", family)
    print(f"{family:3}: {len(out):,} coded papers from {codes_p}")
    return out


def main():
    frames = {f: load(f, *paths) for f, paths in FAMILIES.items()}

    # A column in one family and not the other means the two were built by different code: concatenating
    # would fill the gap with nulls and the difference would never be noticed again.
    cols = {f: set(df.columns) for f, df in frames.items()}
    only = {f: sorted(c - set.intersection(*cols.values())) for f, c in cols.items()}
    if any(only.values()):
        sys.exit("the two codes tables have different columns, so they were not built the same way: "
                 + "; ".join(f"only in {f}: {v}" for f, v in only.items() if v))

    ids = {f: set(df.paper_id) for f, df in frames.items()}
    both = ids["ML"] & ids["NLP"]
    if both:
        sys.exit(f"{len(both)} paper_ids are in both families (e.g. {sorted(both)[:5]}): "
                 f"the families must not overlap")

    df = pd.concat(frames.values(), ignore_index=True)
    out_path = ROOT / arg("--out", "data/db/codes_all.parquet")
    df.to_parquet(out_path, index=False)

    summary = (df.groupby(["family", "year", "scope_group"], dropna=False).size()
                 .rename("papers").reset_index())
    summary.to_csv(str(out_path.with_suffix("")) + "_summary.csv", index=False)

    print(f"\nwrote {out_path.relative_to(ROOT)}: {len(df):,} rows, {len(df.columns)} columns")
    print("  by family and scope_group:")
    for f in FAMILIES:
        s = df[df.family == f]
        groups = ", ".join(f"{g} {int((s.scope_group == g).sum()):,}"
                           for g in ("in", "uncertain", "out"))
        print(f"    {f:3} {len(s):,} ({groups})")
    nulls = df[df.scope_group.isin(["in", "uncertain"])].final_level.isna().sum()
    print(f"  final_level still null in in+uncertain: {int(nulls)}"
          + ("  <- the third pass is not finished for every family" if nulls else ""))
    print(f"  {out_path.with_suffix('').name}_summary.csv: rows per family, year and scope_group")


if __name__ == "__main__":
    main()

"""Assemble data/db/papers.parquet (+ CSV exports) and counts.csv from the interim tables.

Run order (all rebuildable):
    python scripts/download_virtual.py
    python scripts/fetch_virtual_abstracts.py iclr 2026 ; python scripts/fetch_virtual_abstracts.py neurips 2026
    python scripts/download_jmlr.py ; python scripts/download_tmlr_openalex.py ; python scripts/download_neurips_dnb2021.py
    python scripts/build_conferences.py ; python scripts/build_icml.py ; python scripts/build_journals.py
    python scripts/build_database.py
"""
import re, sys, pathlib, unicodedata, json
import pandas as pd
from _common import norm_title  # identical copy in three builders

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from repro import scope  # noqa: E402  (ROOT must be on sys.path first)

INT = ROOT / "data/interim"
DB = ROOT / "data/db"
COLUMNS = ["paper_id", "venue", "year", "track", "title", "abstract", "authors", "source_id", "openreview_id",
           "url", "pdf_url", "abstract_source", "presented_at", "presentation", "tmlr_certifications", "collected_on"]
NOT_HELD = []  # every ML venue-year in scope took place; TMLR started in 2022
# {venue name: years}, from config/scope.toml. TMLR's range starts at 2022 there.
SCOPE = scope.load().ml_scope()


def main():
    DB.mkdir(parents=True, exist_ok=True)
    parts = [pd.read_parquet(INT / f) for f in
             ["conferences.parquet", "icml.parquet", "neurips_dnb2021.parquet", "jmlr.parquet", "tmlr.parquet"]]
    df = pd.concat(parts, ignore_index=True)
    for c in COLUMNS:
        if c not in df:
            df[c] = None
    if "pdf_url" in df and "proceedings_url" in df:
        df["pdf_url"] = df["pdf_url"].fillna(df["proceedings_url"].where(df["proceedings_url"].notna(), None))

    # Journal papers presented at a conference: one row, under the journal, with presented_at filled.
    ex = pd.read_csv(INT / "conferences_excluded.csv")
    ex = ex[ex.reason.str.startswith("journal_presentation:JMLR") | ex.reason.str.startswith("journal_presentation:TMLR")]
    pres = {}
    for r in ex.itertuples():
        pres.setdefault(norm_title(r.title), set()).add(f"{r.venue} {r.year}")
    journal = df.venue.isin(["JMLR", "TMLR"])
    df.loc[journal, "presented_at"] = df.loc[journal, "title"].map(
        lambda t: "; ".join(sorted(pres.get(norm_title(t), []))) or None)
    matched = set(norm_title(t) for t in df.loc[journal & df.presented_at.notna(), "title"])
    unmatched_pres = [(r.venue, r.year, r.reason, r.title) for r in ex.itertuples() if norm_title(r.title) not in matched]

    # Duplicate check: normalized title within a venue-year
    df["_nt"] = df.title.map(norm_title)
    dups = df[df.duplicated(["venue", "year", "_nt"], keep=False)].sort_values(["venue", "year", "_nt"])
    # Cross-venue duplicates (same title at two venues): reported, not dropped
    cross = df[df.duplicated("_nt", keep=False)].sort_values("_nt")
    cross = cross[cross.groupby("_nt").venue.transform("nunique") > 1]

    df = df.drop(columns="_nt")[COLUMNS].sort_values(["venue", "year", "track", "paper_id"]).reset_index(drop=True)
    assert df.paper_id.is_unique, "paper_id must be unique"
    df.to_parquet(DB / "papers.parquet", index=False)
    # CSV exports: full table per venue (abstracts included) and one metadata-only table for all venues
    for v, g in df.groupby("venue"):
        g.to_csv(DB / f"papers_{v.lower()}.csv", index=False)
    df.drop(columns=["abstract"]).to_csv(DB / "papers_metadata.csv", index=False)

    # Checks report
    report = {
        "rows": len(df),
        "missing_abstracts": int((df.abstract_source == "missing").sum()),
        "missing_abstract_share": round(float((df.abstract_source == "missing").mean()), 4),
        "duplicate_titles_within_venue_year": int(len(dups)),
        "same_title_at_two_venues": int(len(cross)),
        "journal_presentations_without_journal_row": len(unmatched_pres),
    }
    (DB / "checks.json").write_text(json.dumps(report, indent=1))
    dups[["paper_id", "venue", "year", "title"]].to_csv(DB / "check_duplicate_titles.csv", index=False)
    cross[["paper_id", "venue", "year", "title"]].to_csv(DB / "check_cross_venue_titles.csv", index=False)
    pd.DataFrame(unmatched_pres, columns=["venue", "year", "reason", "title"]).to_csv(
        DB / "check_unmatched_journal_presentations.csv", index=False)
    df[df.abstract_source == "missing"][["paper_id", "venue", "year", "title", "url"]].to_csv(
        DB / "missing_abstracts.csv", index=False)

    # counts.csv: ours vs official
    off = pd.read_csv(ROOT / "official_counts.csv", dtype={"official_count": "Int64"})
    ours = df.groupby(["venue", "year", "track"]).size().rename("our_count").reset_index()
    grid = pd.DataFrame([(v, y) for v, ys in SCOPE.items() for y in ys], columns=["venue", "year"])
    tot = df.groupby(["venue", "year"]).size().rename("our_count").reset_index().assign(track="ALL")
    ours = pd.concat([grid.merge(ours, how="left"), grid.merge(tot, how="left")], ignore_index=True)
    ours = ours.dropna(subset=["track"])
    c = ours.merge(off, how="outer", on=["venue", "year", "track"])
    c["our_count"] = c["our_count"].fillna(0).astype(int)
    c["gap"] = c["our_count"] - c["official_count"]
    c["gap_pct"] = (100 * c["gap"] / c["official_count"]).round(2)
    c["flag_over_1pct"] = c["gap_pct"].abs() > 1
    has_total = set(map(tuple, off[off.track.eq("ALL") & off.official_count.notna()][["venue", "year"]].values))
    c["status"] = c.apply(lambda r: ("compared at venue-year level (ALL)" if (r.venue, r.year) in has_total and r.track != "ALL"
                                     else "no official number yet") if pd.isna(r.official_count)
                          else ("CHECK" if r.flag_over_1pct else "ok"), axis=1)
    c = c.sort_values(["venue", "year", "track"])
    c.to_csv(ROOT / "counts.csv", index=False)
    print(json.dumps(report, indent=1))
    print(c.to_string(index=False))


if __name__ == "__main__":
    main()

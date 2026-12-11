"""Build one row per paper for the NLP venues: ACL, EMNLP, NAACL, EACL (2020-2026), from the ACL Anthology XML.

Input : data/raw/acl_anthology/<year>.<venue>.xml   (download_acl_anthology.py)
Output: data/db/papers_nlp.parquet, data/db/papers_nlp_<venue>.csv, data/db/checks_nlp.json, counts_nlp.csv

Scope follows INSTRUCTIONS_ML.md Section 2's logic for the ML venues, applied to the Anthology's volumes:
  long / short / main -> track `main`      (the main conference)
  industry            -> track `industry`  (archival, peer-reviewed; "tag, don't drop")
  findings volumes    -> track `findings`  (archival but not presented; tagged so analyses can drop it)
  demo(s), srw, tutorial(s) -> excluded, as demos and tutorials are at the ML venues
  findings volumes `aacl` and `ijcnlp` -> excluded: AACL and IJCNLP are not among the four venues

A paper the Anthology lists twice in one venue-year (one EMNLP 2021 paper is in both Findings and main) is kept
once, under the stronger track (main > industry > findings), as Section 2 keeps one row per paper.

The schema matches data/db/papers.parquet, plus `venue_family` ("nlp"), so the two tables can be concatenated.
Usage: python scripts/build_nlp.py
"""
import json, pathlib, re, xml.etree.ElementTree as ET
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/acl_anthology"
OUT = ROOT / "data/db"
VENUES = {"acl": "ACL", "emnlp": "EMNLP", "naacl": "NAACL", "eacl": "EACL"}
MAIN_VOLUMES = {"long", "short", "main"}
TRACK_VOLUMES = {"industry": "industry"}
EXCLUDED_VOLUMES = {"demo", "demos", "srw", "tutorial", "tutorials"}
EXCLUDED_FINDINGS = {"aacl", "ijcnlp"}  # not among the four venues


def text(el):
    """Flatten an Anthology element: <fixed-case>, <i>, <tex-math> and friends become plain text."""
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else None


def author(el):
    parts = [text(el.find(t)) for t in ("first", "last")]
    name = " ".join(p for p in parts if p)
    return name or text(el.find("affiliation")) or None


def main():
    collected_on = (RAW / "DOWNLOADED_AT").read_text().strip()[:10]
    rows, excluded = [], {}
    for path in sorted(RAW.glob("*.xml")):
        year, coll = path.name.split(".")[0], path.name.split(".")[1]
        year = int(year)
        root = ET.parse(path).getroot()
        for vol in root.findall("volume"):
            vid = vol.get("id")
            if coll == "findings":
                if vid in EXCLUDED_FINDINGS or vid not in VENUES:
                    excluded[f"{year}.findings-{vid}"] = len(vol.findall("paper"))
                    continue
                venue, track = VENUES[vid], "findings"
            else:
                venue = VENUES[coll]
                if vid in MAIN_VOLUMES:
                    track = "main"
                elif vid in TRACK_VOLUMES:
                    track = TRACK_VOLUMES[vid]
                else:
                    if vid not in EXCLUDED_VOLUMES:
                        raise SystemExit(f"unknown volume id {year}.{coll}-{vid}: map it before building")
                    excluded[f"{year}.{coll}-{vid}"] = len(vol.findall("paper"))
                    continue
            for p in vol.findall("paper"):
                if p.get("id") == "0":  # front matter in the older collections
                    continue
                aid = f"{year}.{coll}-{vid}.{p.get('id')}"
                title, abstract = text(p.find("title")), text(p.find("abstract"))
                if not title:
                    continue
                rows.append({
                    "paper_id": f"{venue.lower()}-{year}-{track}-{aid}",
                    "venue": venue, "year": year, "track": track,
                    "title": title, "abstract": abstract,
                    "authors": "; ".join(a for a in (author(a) for a in p.findall("author")) if a) or None,
                    "source_id": aid, "openreview_id": None,
                    "url": f"https://aclanthology.org/{aid}/",
                    "pdf_url": f"https://aclanthology.org/{aid}.pdf",
                    "abstract_source": "venue" if abstract else "missing",
                    "presented_at": None, "presentation": None, "tmlr_certifications": None,
                    "collected_on": collected_on, "venue_family": "nlp",
                })
    df = pd.DataFrame(rows).sort_values(["venue", "year", "track", "source_id"]).reset_index(drop=True)
    assert df.paper_id.is_unique, "duplicate paper_id"

    # One row per paper: the Anthology lists a few papers under two tracks of the same venue-year.
    df["_norm"] = df.title.str.lower().str.replace(r"[^a-z0-9]+", "", regex=True)
    rank = {"main": 0, "industry": 1, "findings": 2}
    order = df._norm.notna() & df._norm.duplicated(keep=False)
    same = df[order].sort_values(["venue", "year", "_norm", "track"], key=lambda c: c.map(rank) if c.name == "track" else c)
    dropped = same[same.duplicated(["venue", "year", "_norm"], keep="first")]
    df = df.drop(index=dropped.index).reset_index(drop=True)

    norm = df._norm
    dups = df[norm.duplicated(keep=False)].assign(norm=norm[norm.duplicated(keep=False)])
    checks = {
        "papers": len(df),
        "by_venue_year_track": df.groupby(["venue", "year", "track"]).size().reset_index(name="n").to_dict("records"),
        "missing_abstracts": int(df.abstract.isna().sum()),
        "missing_abstracts_by_venue_year": df[df.abstract.isna()].groupby(["venue", "year"]).size().to_dict().__str__(),
        "excluded_volumes": excluded,
        "duplicate_normalized_titles_remaining": int(len(dups)),
        "dropped_as_same_paper_two_tracks": dropped[["paper_id", "venue", "year", "track", "title"]].to_dict("records"),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    df = df.drop(columns=["_norm"])
    df.to_parquet(OUT / "papers_nlp.parquet", index=False)
    for v in sorted(df.venue.unique()):
        df[df.venue == v].to_csv(OUT / f"papers_nlp_{v.lower()}.csv", index=False)
    if len(dups):
        dups.sort_values("norm")[["paper_id", "venue", "year", "track", "title"]].to_csv(
            OUT / "check_duplicate_titles_nlp.csv", index=False)
    (OUT / "checks_nlp.json").write_text(json.dumps(checks, indent=2, default=str) + "\n")

    # counts_nlp.csv, in the shape of counts.csv. The Anthology proceedings are both our source and the
    # official published record, as jmlr.org is for JMLR, so there is no independent number to diff against;
    # the program chairs' acceptance figures are the outstanding cross-check.
    note = ("ACL Anthology proceedings XML is both our source and the official published listing; "
            "TODO: cross-check against the program chairs' reported acceptance numbers")
    rows = []
    for (v, y), g in df.groupby(["venue", "year"]):
        rows.append({"venue": v, "year": y, "track": "ALL", "our_count": len(g), "official_count": "",
                     "official_source": note, "gap": "", "gap_pct": "", "flag_over_1pct": "",
                     "status": "no independent official number"})
        for t, gt in g.groupby("track"):
            rows.append({"venue": v, "year": y, "track": t, "our_count": len(gt), "official_count": "",
                         "official_source": "", "gap": "", "gap_pct": "", "flag_over_1pct": "",
                         "status": "compared at venue-year level (ALL)"})
    pd.DataFrame(rows).sort_values(["venue", "year", "track"]).to_csv(ROOT / "counts_nlp.csv", index=False)

    print(f"{len(df):,} papers; {df.abstract.isna().sum()} without an abstract; "
          f"{len(dropped)} dropped as the same paper under two tracks; {len(dups)} titles still shared")
    print("\nexcluded volumes (Section 3 asks for this list):")
    for k, n in sorted(excluded.items()):
        print(f"  {k}: {n}")
    print("\n" + df.pivot_table(index=["venue", "track"], columns="year", values="paper_id",
                                aggfunc="count", fill_value=0).to_string())


if __name__ == "__main__":
    main()

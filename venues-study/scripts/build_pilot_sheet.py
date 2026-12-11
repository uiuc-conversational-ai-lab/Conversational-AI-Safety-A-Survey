"""Write the 50-row pilot sheet a person checks before the full coding run (study lead, 2026-11-26).

One row per pilot paper: title, abstract and link first, then the codes from each pass, then the flags that
say where to look - whether the two passes disagree, whether the evidence quote was found in the text sent,
and each pass's confidence.

Input : the pilot's merged codes (build_codes.py --out), plus data/db/papers.parquet for title/abstract/link
        and runs/<pass>/evidence_not_found.csv if present
Output: data/interim/pilot_sheet.csv  (and .xlsx when openpyxl is installed), ready to paste into the Sheet

Usage: python scripts/build_pilot_sheet.py [--codes data/interim/codes_pilot.parquet]
                                           [--out data/interim/pilot_sheet.csv]
"""
import pathlib, sys
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIELDS = ["in_scope", "level", "type", "span", "topics", "topics_other", "mitigation_stage",
          "system_type", "failure_source", "domain", "modality", "language"]


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def main():
    src = ROOT / arg("--codes", "data/interim/codes_pilot.parquet")
    if not src.exists():
        sys.exit(f"{src.relative_to(ROOT)} not found: run the pilot, then build_codes.py --out that path")
    c = pd.read_parquet(src)
    papers = pd.read_parquet(ROOT / "data/db/papers.parquet",
                             columns=["paper_id", "venue", "year", "title", "abstract", "url"])
    df = c.merge(papers, on="paper_id", how="left")

    single = bool(df.get("single_pass", pd.Series([False])).iloc[0])
    cols = ["paper_id", "venue", "year", "title", "abstract", "url"]
    for f in FIELDS:
        if single:
            cols.append(f)
        else:
            cols += [f"{f}_A", f"{f}_B"]
            if f in ("level", "type", "span"):
                df[f"{f}_agree"] = df[f"{f}_A"] == df[f"{f}_B"]
                cols.append(f"{f}_agree")
    for extra in ("reason", "evidence", "confidence"):
        cols += [c2 for c2 in (extra, f"{extra}_A", f"{extra}_B") if c2 in df.columns]
    cols += [c2 for c2 in ("evidence_found", "abstract_only", "disagree", "needs_person") if c2 in df.columns]
    cols += ["check_label", "check_level", "check_note"]
    for c2 in ("check_label", "check_level", "check_note"):
        df[c2] = ""                                   # empty columns for the person checking

    out = df[[c2 for c2 in cols if c2 in df.columns]].copy()
    out["topics_A"] = out.get("topics_A", out.get("topics")).apply(
        lambda t: "; ".join(t) if isinstance(t, (list, tuple)) else t)
    if "topics_B" in out:
        out["topics_B"] = out.topics_B.apply(lambda t: "; ".join(t) if isinstance(t, (list, tuple)) else t)
    dest = ROOT / arg("--out", "data/interim/pilot_sheet.csv")
    dest.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(dest, index=False)
    try:
        out.to_excel(dest.with_suffix(".xlsx"), index=False)
        extra = f" and {dest.with_suffix('.xlsx').name}"
    except (ImportError, ModuleNotFoundError):
        extra = " (install openpyxl for an .xlsx too)"
    n_dis = int(df.disagree.sum()) if "disagree" in df else 0
    print(f"{len(out)} rows -> {dest.relative_to(ROOT)}{extra}")
    print(f"{n_dis} rows where the passes disagree on level, type or span; "
          f"empty check_label / check_level / check_note columns are for the reviewer")


if __name__ == "__main__":
    main()

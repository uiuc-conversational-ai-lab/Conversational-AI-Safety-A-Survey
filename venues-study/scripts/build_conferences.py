"""Build one row per accepted paper for NeurIPS and ICLR from the raw virtual-site exports, and a track
lookup (position papers) for ICML, whose paper rows come from PMLR (build_icml.py).

Input : data/raw/virtual/<venue>-<year>.json (see download_virtual.py)
Abstracts missing from an export (ICLR 2026, NeurIPS 2026) come from the paper pages fetched by
fetch_virtual_abstracts.py.
Output: data/interim/conferences.parquet  (NeurIPS and ICLR papers)
        data/interim/icml_virtual_tracks.parquet (ICML title/OpenReview id -> track)
        data/interim/conferences_excluded.csv (events dropped, with the reason)

Rules (INSTRUCTIONS Section 2):
- one row per paper: Oral/Spotlight events duplicate a Poster event and are merged into it by title;
- track from the OpenReview group in `sourceurl` (main / db_ed / position), or from the title prefix
  "Position:" for ICML 2024;
- journal presentations (JMLR, TMLR, Annals of Statistics, ReScience), reproducibility-challenge papers,
  the ICLR Blogpost track and NeurIPS side programmes are excluded here; JMLR/TMLR papers are kept in their
  own journal rows (build_journals.py) and linked through `presented_at`.
"""
import json, re, pathlib, datetime, unicodedata
import pandas as pd
from _common import norm_title  # identical copy in three builders

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/virtual"
OUT = ROOT / "data/interim"
VENUE_NAME = {"neurips": "NeurIPS", "icml": "ICML", "iclr": "ICLR"}
EVENT_RANK = {"Poster": 0, "Spotlight": 1, "Oral": 2}


NON_PAPER = re.compile(r"^(lightning talks?|poster session|oral session|spotlight session)\b", re.I)


def classify(venue, year, ev):
    """Return (track, exclusion_reason). track is None when excluded."""
    if NON_PAPER.match(ev.get("name") or "") or not ev.get("authors"):
        return None, "not_a_paper"
    src = (ev.get("sourceurl") or "").strip()
    src_l = src.lower()
    url = ev.get("paper_url") or ""
    title = ev.get("name") or ""
    if "jmlr" in src_l:
        return None, "journal_presentation:JMLR"
    if "tmlr" in src_l:
        return None, "journal_presentation:TMLR"
    if "ann-stats" in src_l or "annals" in src_l or "_aos" in src_l:
        return None, "journal_presentation:AnnStat"
    if "rescience" in src_l:
        return None, "journal_presentation:ReScience"
    if "reproducibility" in src_l or "mlrc" in src_l:
        return None, "reproducibility_challenge"
    if "blogpost" in src_l:
        return None, "iclr_blogpost_track"
    if "tinypaper" in src_l.replace("_", ""):
        return None, "iclr_tiny_papers"
    if "bridging-the-future" in src_l:
        return None, "neurips_side_programme"
    if "journal-track" in src_l or "journal_track" in src_l:
        return None, "journal_presentation:other"
    if "datasets_and_benchmarks" in src_l or "evaluations_and_datasets" in src_l \
            or "Datasets_and_Benchmarks" in url:
        return "db_ed", None
    if "position_paper_track" in src_l:
        return "position", None
    if venue == "icml" and year == 2024 and re.match(r"\s*position\s*:", title, re.I):
        return "position", None
    if src == "" or "conference" in src_l or "cmt3.research.microsoft.com" in src_l:
        return "main", None
    return None, f"unrecognised_source:{src[:80]}"


def openreview_id(ev):
    for u in [ev.get("paper_url") or ""] + [m.get("uri") or "" for m in ev.get("eventmedia") or []]:
        m = re.search(r"openreview\.net/(?:forum|pdf)\?id=([A-Za-z0-9_\-]+)", u)
        if m:
            return m.group(1)
    return None


def proceedings_url(ev):
    for u in [ev.get("paper_url") or ""] + [m.get("uri") or "" for m in ev.get("eventmedia") or []]:
        if "proceedings.neurips.cc" in u or "papers.nips.cc" in u or "proceedings.mlr.press" in u:
            return u
    return None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for line in (RAW / "MANIFEST.jsonl").read_text().splitlines():
        rec = json.loads(line)
        manifest[(rec["venue"], rec["year"])] = rec
    rows, excluded = [], []
    for path in sorted(RAW.glob("*-20*.json")):
        venue, year = path.stem.split("-")
        year = int(year)
        events = json.loads(path.read_text())["results"]
        page_abs = {}
        pages = ROOT / f"data/raw/virtual_pages/{venue}-{year}.jsonl"
        if pages.exists():
            for line in pages.read_text().splitlines():
                rec = json.loads(line)
                if rec.get("status") == 200 and rec.get("abstract"):
                    page_abs[rec["event_id"]] = rec["abstract"]
        for ev in events:
            if not (ev.get("abstract") or "").strip() and ev.get("id") in page_abs:
                ev["abstract"] = page_abs[ev["id"]]
                ev["_abstract_source"] = "venue_page"
        collected_on = manifest[(venue, year)]["downloaded_at"][:10]
        papers = {}  # every key of a paper (("or", openreview id), ("t", normalized title)) -> its slot
        slots = []   # one dict per paper
        for ev in events:
            track, reason = classify(venue, year, ev)
            if track is None:
                excluded.append({"venue": VENUE_NAME[venue], "year": year, "event_id": ev.get("id"),
                                 "eventtype": ev.get("eventtype"), "title": ev.get("name"),
                                 "sourceurl": ev.get("sourceurl"), "reason": reason})
                continue
            orid = openreview_id(ev)
            keys = [("t", norm_title(ev.get("name")))] + ([("or", orid)] if orid else [])
            slot = next((papers[k] for k in keys if k in papers), None)
            if slot is None:
                slot = {"p": None}
                slots.append(slot)
            for k in keys:
                papers[k] = slot
            rank = EVENT_RANK.get(ev.get("eventtype"), 9)
            prev = slot["p"]
            if prev is None or rank < prev["_rank"]:
                merged_types = (prev["_types"] if prev else set()) | {ev.get("eventtype")}
                abstract = (ev.get("abstract") or "").strip() or (prev["abstract"] if prev else "")
                orid = orid or (prev["openreview_id"] if prev else None)
                slot["p"] = {
                    "_rank": rank, "_types": merged_types, "_track_votes": [track] + (prev["_track_votes"] if prev else []),
                    "venue": VENUE_NAME[venue], "year": year, "track": track,
                    "title": (ev.get("name") or "").strip(),
                    "abstract": abstract,
                    "authors": "; ".join(a.get("fullname", "") for a in ev.get("authors") or []),
                    "openreview_id": orid,
                    "proceedings_url": proceedings_url(ev) or (prev["proceedings_url"] if prev else None),
                    "virtual_event_id": ev.get("id"),
                    "virtualsite_url": ev.get("virtualsite_url"),
                    "decision": ev.get("decision"),
                    "abstract_source": ev.get("_abstract_source", "venue") if abstract else "missing",
                    "collected_on": collected_on,
                }
            else:
                prev["_types"].add(ev.get("eventtype"))
                prev["_track_votes"].append(track)
                if not prev["abstract"] and (ev.get("abstract") or "").strip():
                    prev["abstract"] = ev["abstract"].strip()
                prev["openreview_id"] = prev["openreview_id"] or orid
                prev["proceedings_url"] = prev["proceedings_url"] or proceedings_url(ev)
        for p in (s["p"] for s in slots):
            votes = p.pop("_track_votes")
            # a paper listed under a specific track anywhere keeps that track
            for t in ("position", "db_ed"):
                if t in votes:
                    p["track"] = t
            types = p.pop("_types")
            p.pop("_rank")
            p["presentation"] = "oral" if "Oral" in types else ("spotlight" if "Spotlight" in types else "poster")
            rows.append(p)
    df = pd.DataFrame(rows)
    # merge accidental duplicates created by a paper appearing under two track labels
    df = df.sort_values(["venue", "year", "title"]).reset_index(drop=True)
    df["source_id"] = df["openreview_id"].fillna(df["proceedings_url"].str.extract(r"hash/([0-9a-f]+)-")[0])
    df["source_id"] = df["source_id"].fillna(df["proceedings_url"].str.extract(r"mlr\.press/v\d+/([^/.]+)\.html")[0])
    df["source_id"] = df["source_id"].fillna("ve" + df["virtual_event_id"].astype(str))
    df["paper_id"] = (df["venue"].str.lower() + "-" + df["year"].astype(str) + "-" + df["track"] + "-" + df["source_id"])
    df["url"] = df["openreview_id"].map(lambda x: f"https://openreview.net/forum?id={x}" if x else None).fillna(df["proceedings_url"])
    # Fill abstracts still missing from OpenReview notes (read-only download, fetch_openreview_abstracts.py)
    for f in sorted((ROOT / "data/raw/openreview").glob("*.jsonl")):
        orabs = {}
        for line in f.read_text().splitlines():
            n = json.loads(line)
            a = (n.get("content", {}).get("abstract") or {})
            a = a.get("value") if isinstance(a, dict) else a
            if a:
                orabs[n["id"]] = re.sub(r"\s+", " ", a).strip()
        need = df["abstract"].eq("") & df["openreview_id"].isin(orabs)
        df.loc[need, "abstract"] = df.loc[need, "openreview_id"].map(orabs)
        df.loc[need, "abstract_source"] = "openreview"
    df.loc[df["abstract"].eq(""), "abstract_source"] = "missing"
    icml = df[df.venue.eq("ICML")][["year", "track", "title", "openreview_id"]]
    icml.to_parquet(OUT / "icml_virtual_tracks.parquet", index=False)
    df = df[~df.venue.eq("ICML")]
    df.to_parquet(OUT / "conferences.parquet", index=False)
    pd.DataFrame(excluded).to_csv(OUT / "conferences_excluded.csv", index=False)
    print(df.groupby(["venue", "year", "track"]).size().unstack(fill_value=0))
    print("excluded events:", len(excluded))
    print("dup paper_id:", df["paper_id"].duplicated().sum(), " missing abstracts:", (df.abstract_source == "missing").sum())


if __name__ == "__main__":
    main()

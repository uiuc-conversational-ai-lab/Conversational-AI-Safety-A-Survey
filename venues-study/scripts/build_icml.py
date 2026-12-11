"""Build one row per ICML paper (2020-2026) from the PMLR volume bibliographies, which carry abstracts.

Input : data/raw/pmlr/v<NNN>.bib (proceedings.mlr.press/v<NNN>/assets/bib/bibliography.bib)
        data/raw/pmlr/index-v<NNN>.html (2024-26 volume pages: PMLR key -> OpenReview id)
        data/interim/icml_virtual_tracks.parquet (from build_conferences.py: position-paper track)
Output: data/interim/icml.parquet

Track: `position` when the paper is in ICML's Position Paper Track on the conference site (2025-26), or its
title starts with "Position:" (2024, when position papers sat inside the main proceedings); else `main`.
"""
import re, sys, pathlib, unicodedata
import pandas as pd
from bs4 import BeautifulSoup
from _common import norm_title  # identical copy in three builders


def openreview_ids(vol):
    """PMLR key -> OpenReview forum id, read from the volume's index page when downloaded."""
    path = RAW / f"index-v{vol}.html"
    out = {}
    if path.exists():
        for p in BeautifulSoup(path.read_text(errors="replace"), "html.parser").select("div.paper"):
            abs_a = p.find("a", href=re.compile(r"/v\d+/[^/]+\.html"))
            or_a = p.find("a", href=re.compile(r"openreview\.net/forum\?id="))
            if abs_a and or_a:
                key = re.search(r"/v\d+/([^/]+)\.html", abs_a["href"]).group(1)
                out[key] = re.search(r"id=([A-Za-z0-9_\-]+)", or_a["href"]).group(1)
    return out

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from repro import scope  # noqa: E402  (ROOT must be on sys.path first)
RAW = ROOT / "data/raw/pmlr"
# {PMLR volume: year}, from config/scope.toml. A new ICML year needs its volume
# number looked up and added there; download_pmlr.py fetches it.
VOLUMES = scope.load().pmlr_volumes()


def parse_bib(text):
    """Minimal parser for PMLR's bibliography.bib: entries of `key = {value}` with nested braces."""
    entries = []
    for m in re.finditer(r"@InProceedings\{([^,]+),", text):
        i, fields = m.end(), {"key": m.group(1)}
        while True:
            fm = re.compile(r"\s*([A-Za-z_]+)\s*=\s*").match(text, i)
            if not fm or text[fm.end()] != "{":
                break
            j, depth = fm.end(), 0
            while True:
                c = text[j]
                depth += c == "{"
                depth -= c == "}"
                j += 1
                if depth == 0:
                    break
            fields[fm.group(1).lower()] = text[fm.end() + 1:j - 1]
            k = j
            while k < len(text) and text[k] in " \t\r\n,":
                k += 1
            i = k
            if text[i:i + 1] == "}":
                break
        entries.append(fields)
    return entries


def clean(s):
    s = re.sub(r"\\[a-zA-Z]+\s*", "", s or "")
    s = s.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", s).strip()


def authors(s):
    out = []
    for a in clean(s).split(" and "):
        parts = [p.strip() for p in a.split(",", 1)]
        out.append(f"{parts[1]} {parts[0]}" if len(parts) == 2 else parts[0])
    return "; ".join(out)


def main():
    tracks = pd.read_parquet(ROOT / "data/interim/icml_virtual_tracks.parquet")
    pos_t = tracks[tracks.track.eq("position")]
    pos = {(r.year, norm_title(r.title)) for r in pos_t.itertuples()}
    pos_or = set(pos_t.openreview_id.dropna())
    collected_on = (RAW / "DOWNLOADED_AT").read_text().strip()[:10]
    rows = []
    for vol, year in VOLUMES.items():
        orids = openreview_ids(vol)
        for e in parse_bib((RAW / f"v{vol}.bib").read_text(errors="replace")):
            title = clean(e.get("title"))
            key = e["key"].replace(f"pmlr-v{vol}-", "")
            orid = orids.get(key)
            is_pos = (year, norm_title(title)) in pos or orid in pos_or or (year == 2024 and re.match(r"position\s*:", title, re.I))
            abstract = clean(e.get("abstract"))
            rows.append({
                "venue": "ICML", "year": year, "track": "position" if is_pos else "main",
                "title": title, "abstract": abstract, "authors": authors(e.get("author")),
                "source_id": key, "openreview_id": orid, "url": e.get("url"), "pdf_url": e.get("pdf"),
                "abstract_source": "venue" if abstract else "missing", "collected_on": collected_on,
            })
    df = pd.DataFrame(rows)
    df["paper_id"] = "icml-" + df.year.astype(str) + "-" + df.track + "-" + df.source_id
    df.to_parquet(ROOT / "data/interim/icml.parquet", index=False)
    print(df.groupby(["year", "track"]).size().unstack(fill_value=0))
    print("missing abstracts:", (df.abstract_source == "missing").sum(), " dup ids:", df.paper_id.duplicated().sum())
    # position papers on the conference site that were not matched to a PMLR entry
    got_t = {(r.year, norm_title(r.title)) for r in df[df.track.eq("position")].itertuples()}
    got_or = set(df.loc[df.track.eq("position"), "openreview_id"].dropna())
    unmatched = [r for r in pos_t.itertuples() if (r.year, norm_title(r.title)) not in got_t and r.openreview_id not in got_or]
    print("position papers on icml.cc not found in PMLR:", len(unmatched))
    for r in unmatched:
        print("  ", r.year, r.openreview_id, r.title[:90])


if __name__ == "__main__":
    main()

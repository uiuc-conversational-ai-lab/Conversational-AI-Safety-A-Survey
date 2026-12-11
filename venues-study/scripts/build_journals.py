"""Build one row per paper for JMLR (v21-27), TMLR (2022-2026) and the NeurIPS 2021 Datasets and
Benchmarks track (its own proceedings site).

Input : data/raw/jmlr/index-v<NN>.html, data/raw/jmlr/abs-v<NN>.jsonl   (download_jmlr.py)
        data/raw/tmlr/openalex-tmlr.jsonl                                (download_tmlr_openalex.py)
        data/raw/neurips_dnb2021/abs.jsonl                               (download_neurips_dnb2021.py)
Output: data/interim/jmlr.parquet, data/interim/tmlr.parquet, data/interim/neurips_dnb2021.parquet
"""
import json, re, sys, pathlib, unicodedata
import pandas as pd
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from repro import scope  # noqa: E402  (ROOT must be on sys.path first)
RAW = ROOT / "data/raw"
OUT = ROOT / "data/interim"
# {JMLR volume: year}, from config/scope.toml: volume 21 is 2020, one per year.
JMLR_YEARS = scope.load().jmlr_volumes()


def fix_mojibake(s):
    """Pages saved with a wrong guessed charset (UTF-8 read as Latin-1) are repaired here."""
    if s and re.search(r"[ÃÂâ][\x80-\xbf]", s):
        try:
            return s.encode("latin-1").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            return s
    return s


def ws(s):
    return re.sub(r"\s+", " ", s or "").strip()


def build_jmlr():
    rows = []
    for vol, year in JMLR_YEARS.items():
        idx = RAW / f"jmlr/index-v{vol}.html"
        absf = RAW / f"jmlr/abs-v{vol}.jsonl"
        if not idx.exists():
            continue
        soup = BeautifulSoup(idx.read_text(errors="replace"), "html.parser")
        meta = {}
        for dl in soup.select("dl"):
            a = dl.find("a", string=re.compile("abs"))
            if a and a.get("href"):
                meta[a["href"]] = {"index_title": ws(dl.dt.get_text(" ")) if dl.dt else "",
                                   "mloss": "open source software" in dl.get_text(" ").lower()}
        pages = {}
        if absf.exists():
            for line in absf.read_text().splitlines():
                rec = json.loads(line)
                if rec.get("status") == 200:
                    pages[rec["path"]] = rec
        for path, m in meta.items():
            rec = pages.get(path)
            title, authors, abstract, fetched = m["index_title"], "", "", None
            if rec:
                s = BeautifulSoup(fix_mojibake(rec["html"]), "html.parser")
                c = s.select_one("#content") or s
                title = ws(c.h2.get_text(" ")) if c.h2 else title
                au = c.find("b")
                authors = "; ".join(x.strip() for x in au.get_text(" ").split(",")) if au else ""
                ab = c.select_one("p.abstract")
                abstract = ws(ab.get_text(" ")) if ab else ""
                fetched = rec["fetched_at"][:10]
            jid = re.search(r"/v\d+/([^/]+)\.html", path).group(1)
            rows.append({"venue": "JMLR", "year": year, "track": "mloss" if m["mloss"] else "journal",
                         "title": title, "abstract": abstract, "authors": authors, "source_id": jid,
                         "url": f"https://www.jmlr.org/papers/v{vol}/{jid}.html",
                         "pdf_url": f"https://www.jmlr.org/papers/volume{vol}/{jid}/{jid}.pdf",
                         "abstract_source": "venue" if abstract else "missing", "collected_on": fetched})
    df = pd.DataFrame(rows)
    df["paper_id"] = "jmlr-" + df.year.astype(str) + "-" + df.track + "-" + df.source_id
    df.to_parquet(OUT / "jmlr.parquet", index=False)
    return df


def inverted_to_text(inv):
    if not inv:
        return ""
    pos = sorted((i, w) for w, idxs in inv.items() for i in idxs)
    return " ".join(w for _, w in pos)


def build_tmlr():
    """OpenReview (accepted notes, venueid TMLR) is the source; the year is the publication (acceptance)
    date. OpenAlex is used only when the OpenReview download is absent."""
    orp = RAW / "tmlr/openreview-tmlr.jsonl"
    if not orp.exists():
        return build_tmlr_openalex()
    import datetime
    collected = (RAW / "tmlr/OPENREVIEW_DOWNLOADED_AT").read_text().split("\n")[0][:10]
    rows = []
    for line in orp.read_text().splitlines():
        n = json.loads(line)
        c = {k: (v.get("value") if isinstance(v, dict) else v) for k, v in n.get("content", {}).items()}
        t = n.get("pdate") or n.get("odate") or n.get("cdate")
        year = datetime.datetime.fromtimestamp(t / 1000, datetime.timezone.utc).year
        abstract = ws(c.get("abstract"))
        rows.append({"venue": "TMLR", "year": year, "track": "journal", "title": ws(c.get("title")),
                     "abstract": abstract, "authors": "; ".join(c.get("authors") or []),
                     "source_id": n["id"], "openreview_id": n["id"],
                     "url": f"https://openreview.net/forum?id={n['id']}",
                     "pdf_url": f"https://openreview.net/pdf?id={n['id']}",
                     "tmlr_certifications": "; ".join(c.get("certifications") or []) or None,
                     "abstract_source": "venue" if abstract else "missing", "collected_on": collected})
    df = pd.DataFrame(rows)
    df = df[df.year.between(2022, 2026)]
    df["paper_id"] = "tmlr-" + df.year.astype(str) + "-journal-" + df.source_id
    df.to_parquet(OUT / "tmlr.parquet", index=False)
    return df


def build_tmlr_openalex():
    rows, seen = [], set()
    collected = (RAW / "tmlr/DOWNLOADED_AT").read_text().split("\n")[0][:10]
    for line in (RAW / "tmlr/openalex-tmlr.jsonl").read_text().splitlines():
        w = json.loads(line)
        if w.get("type") in ("paratext", "erratum", "letter", "editorial"):
            continue
        urls = [w.get("primary_location", {}).get("landing_page_url") or ""] + \
               [(l or {}).get("landing_page_url") or "" for l in w.get("locations") or []]
        orid = next((m.group(1) for u in urls for m in [re.search(r"openreview\.net/(?:forum|pdf)\?id=([A-Za-z0-9_\-]+)", u)] if m), None)
        title = ws(w.get("title") or w.get("display_name"))
        key = orid or unicodedata.normalize("NFKD", title).lower()
        if not title or key in seen:
            continue
        seen.add(key)
        abstract = ws(inverted_to_text(w.get("abstract_inverted_index")))
        rows.append({"venue": "TMLR", "year": w.get("publication_year"), "track": "journal",
                     "title": title, "abstract": abstract,
                     "authors": "; ".join(a["author"]["display_name"] for a in w.get("authorships") or []),
                     "source_id": orid or w["id"].rsplit("/", 1)[-1], "openreview_id": orid,
                     "openalex_id": w["id"].rsplit("/", 1)[-1], "doi": w.get("doi"),
                     "url": f"https://openreview.net/forum?id={orid}" if orid else (w.get("doi") or w["id"]),
                     "pdf_url": f"https://openreview.net/pdf?id={orid}" if orid else None,
                     "abstract_source": "openalex" if abstract else "missing", "collected_on": collected})
    df = pd.DataFrame(rows)
    df["paper_id"] = "tmlr-" + df.year.astype(str) + "-journal-" + df.source_id
    df.to_parquet(OUT / "tmlr.parquet", index=False)
    return df


def build_dnb2021():
    rows = []
    for line in (RAW / "neurips_dnb2021/abs.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if rec.get("status") != 200:
            continue
        s = BeautifulSoup(rec["html"], "html.parser")
        heads = s.find_all("h4")
        title = ws(heads[0].get_text(" ")) if heads else ""

        def after(label):
            h = next((h for h in heads if ws(h.get_text()) == label), None)
            p = h.find_next("p") if h else None
            return ws(p.get_text(" ")) if p else ""
        h = re.search(r"hash/([0-9a-f]+)-Abstract-(round\d)", rec["path"])
        abstract = after("Abstract")
        rows.append({"venue": "NeurIPS", "year": 2021, "track": "db_ed", "title": title, "abstract": abstract,
                     "authors": "; ".join(a.strip() for a in after("Authors").split(",")),
                     "source_id": h.group(1), "url": rec["url"], "pdf_url": None,
                     "dnb_round": h.group(2), "presentation": None,
                     "abstract_source": "venue" if abstract else "missing", "collected_on": rec["fetched_at"][:10]})
    df = pd.DataFrame(rows)
    df["source_id"] = df.dnb_round + "-" + df.source_id  # hashes repeat across the two rounds
    df["paper_id"] = "neurips-2021-db_ed-" + df.source_id
    df.to_parquet(OUT / "neurips_dnb2021.parquet", index=False)
    return df


if __name__ == "__main__":
    for name, fn in [("JMLR", build_jmlr), ("TMLR", build_tmlr), ("NeurIPS D&B 2021", build_dnb2021)]:
        d = fn()
        print(f"== {name}: {len(d)} rows, missing abstracts {(d.abstract_source == 'missing').sum()}, dup ids {d.paper_id.duplicated().sum()}")
        print(d.groupby(["year", "track"]).size().to_string())

"""Download TMLR papers (2022-2026) from OpenAlex.

Why OpenAlex: the OpenReview API (TMLR's home) currently answers anonymous requests with a challenge page,
and DBLP does the same. OpenAlex indexes TMLR as source S4393919742 (ISSN 2835-8856). Its coverage is
checked in counts.csv; when OpenReview access is available (an OpenReview login with openreview-py),
replace this source and rerun build_database.py.

Raw output: data/raw/tmlr/openalex-tmlr.jsonl (one OpenAlex work per line, untouched).
Usage: python scripts/download_tmlr_openalex.py
"""
import json, time, datetime, pathlib
import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data/raw/tmlr"
SOURCE = "S4393919742"
HEADERS = {"User-Agent": "ml-safety-papers-literature-study/0.1 (research; contact via repository)"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "openalex-tmlr.jsonl"
    page, n = 1, 0
    with path.open("w") as f:
        while True:
            r = requests.get("https://api.openalex.org/works", headers=HEADERS, timeout=120, params={
                "filter": f"primary_location.source.id:{SOURCE},publication_year:2022-2026",
                "per_page": 200, "page": page})
            r.raise_for_status()
            d = r.json()
            for w in d["results"]:
                f.write(json.dumps(w) + "\n")
                n += 1
            if not d["results"] or page * 200 >= d["meta"]["count"]:
                break
            page += 1  # page-number paging needs no API key and reaches 10,000 results (TMLR has ~5,000)
            time.sleep(1)
    (OUT / "DOWNLOADED_AT").write_text(datetime.datetime.now(datetime.timezone.utc).isoformat() + f"\nworks: {n}\n")
    print("works:", n)


if __name__ == "__main__":
    main()

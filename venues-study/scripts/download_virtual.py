"""Download the official accepted-paper exports of NeurIPS, ICML and ICLR
(the conferences' own virtual-site JSON, <venue>.cc/static/virtual/data/<venue>-<year>-orals-posters.json).

Raw files are stored untouched in data/raw/virtual/ with a manifest (URL, date, sha256, HTTP status).
Usage: python scripts/download_virtual.py [--force]
"""
import hashlib, json, sys, time, datetime, pathlib, requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from repro import scope  # noqa: E402  (ROOT must be on sys.path first)
OUT = ROOT / "data/raw/virtual"
# Which conferences publish a virtual-site export, and for which years: from
# config/scope.toml, so adding a year is one edit there rather than one per script.
SCOPE = scope.load()
VENUES = SCOPE.virtual_hosts()
HEADERS = {"User-Agent": "ml-safety-papers-literature-study/0.1 (research; contact via repository)"}


def main(force=False):
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_path = OUT / "MANIFEST.jsonl"
    rows = []
    for venue, host in VENUES.items():
        for year in SCOPE.venue(venue).years:
            url = f"{host}/static/virtual/data/{venue}-{year}-orals-posters.json"
            path = OUT / f"{venue}-{year}.json"
            if path.exists() and not force:
                print("skip", path.name)
                continue
            r = requests.get(url, headers=HEADERS, timeout=120)
            rec = {"venue": venue, "year": year, "url": url, "status": r.status_code,
                   "downloaded_at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
            if r.ok:
                path.write_bytes(r.content)
                rec.update(sha256=hashlib.sha256(r.content).hexdigest(), bytes=len(r.content),
                           n_results=len(r.json().get("results", [])))
            rows.append(rec)
            print(rec)
            time.sleep(3)
    with manifest_path.open("a") as f:
        for rec in rows:
            f.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    main(force="--force" in sys.argv)

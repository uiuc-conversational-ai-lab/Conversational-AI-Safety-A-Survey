"""Download the ACL Anthology XML collections for ACL, EMNLP, NAACL, EACL and Findings, 2020-2026.

The Anthology's XML under data/xml/ in acl-org/acl-anthology is its canonical bulk source: one file per
collection (`<year>.<venue>.xml`), every paper with title, authors and abstract. Findings live in
`<year>.findings.xml`, with one volume per venue.

Raw files: data/raw/acl_anthology/<year>.<venue>.xml, plus MANIFEST.jsonl (sha256, size, url) and DOWNLOADED_AT.
A collection that does not exist (no NAACL in 2026, no EACL in 2025) is recorded as missing, never invented.
Usage: python scripts/download_acl_anthology.py [--delay 1.0] [--force]
"""
import argparse, datetime, hashlib, json, pathlib, sys, time
from _common import now
import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from repro import scope  # noqa: E402  (ROOT must be on sys.path first)
OUT = ROOT / "data/raw/acl_anthology"
BASE = "https://raw.githubusercontent.com/acl-org/acl-anthology/master/data/xml"
SCOPE = scope.load()
YEARS = SCOPE.years()
COLLECTIONS = list(SCOPE.anthology_collections)
HEADERS = {"User-Agent": "ml-safety-papers-literature-study/0.1 (research; contact via repository)"}


def main(delay, force):
    OUT.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers.update(HEADERS)
    manifest, missing = [], []
    for year in YEARS:
        for coll in COLLECTIONS:
            name = f"{year}.{coll}.xml"
            dest = OUT / name
            url = f"{BASE}/{name}"
            if dest.exists() and not force:
                body = dest.read_bytes()
            else:
                r = s.get(url, timeout=120)
                time.sleep(delay)
                if r.status_code == 404:
                    missing.append(name)
                    print(f"  {name}: not in the Anthology (venue did not run this year)", flush=True)
                    continue
                r.raise_for_status()
                body = r.content
                dest.write_bytes(body)
            manifest.append({"file": name, "url": url, "bytes": len(body),
                             "sha256": hashlib.sha256(body).hexdigest(), "downloaded_at": now()})
            print(f"  {name}: {len(body):,} bytes", flush=True)
    (OUT / "MANIFEST.jsonl").write_text("".join(json.dumps(m) + "\n" for m in manifest))
    (OUT / "DOWNLOADED_AT").write_text(now() + "\n")
    (OUT / "MISSING").write_text("".join(m + "\n" for m in missing))
    print(f"\n{len(manifest)} collections downloaded, {len(missing)} absent: {', '.join(missing) or 'none'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--delay", type=float, default=1.0)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    sys.exit(main(a.delay, a.force))

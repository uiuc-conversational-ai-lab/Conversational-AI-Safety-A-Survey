"""Download the NeurIPS 2021 Datasets and Benchmarks track, which has its own proceedings site
(datasets-benchmarks-proceedings.neurips.cc) and is missing from the NeurIPS 2021 virtual-site export.

Raw output: data/raw/neurips_dnb2021/index.html and abs.jsonl (one record per paper page).
Usage: python scripts/download_neurips_dnb2021.py
"""
import json, time, datetime, pathlib, re
import requests
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data/raw/neurips_dnb2021"
BASE = "https://datasets-benchmarks-proceedings.neurips.cc"
HEADERS = {"User-Agent": "ml-safety-papers-literature-study/0.1 (research; contact via repository)"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers.update(HEADERS)
    r = s.get(f"{BASE}/paper/2021", timeout=60)
    r.raise_for_status()
    (OUT / "index.html").write_bytes(r.content)
    soup = BeautifulSoup(r.text, "html.parser")
    links = sorted({a["href"] for a in soup.find_all("a", href=True) if re.search(r"/hash/[0-9a-f]+-Abstract", a["href"])})
    print("papers:", len(links))
    with (OUT / "abs.jsonl").open("w") as f:
        for h in links:
            url = BASE + h if h.startswith("/") else h
            rec = {"path": h, "url": url, "fetched_at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
            p = s.get(url, timeout=60)
            rec["status"] = p.status_code
            if p.ok:
                rec["html"] = p.text
            f.write(json.dumps(rec) + "\n")
            time.sleep(1)


if __name__ == "__main__":
    main()

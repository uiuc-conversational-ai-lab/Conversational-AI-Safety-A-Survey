"""Download the JMLR volumes in scope: the volume index pages and every paper's abstract page.

Volumes and years come from config/scope.toml (volume 21 = 2020, one per year).

Raw files: data/raw/jmlr/index-v<NN>.html and data/raw/jmlr/abs-v<NN>.jsonl (one record per paper page).
Resumable and polite (one request per --delay seconds, default 1.0).
Usage: python scripts/download_jmlr.py [--delay 1.0]
"""
import json, sys, time, datetime, pathlib, re
from _common import now
import requests
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from repro import scope  # noqa: E402  (ROOT must be on sys.path first)

OUT = ROOT / "data/raw/jmlr"
BASE = "https://www.jmlr.org"
# {JMLR volume: year}, from config/scope.toml - the same mapping build_journals.py
# reads, so the download and the build can no longer disagree about which volumes exist.
VOLUMES = scope.load().jmlr_volumes()
HEADERS = {"User-Agent": "ml-safety-papers-literature-study/0.1 (research; contact via repository)"}


def main(delay):
    OUT.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers.update(HEADERS)
    for vol in VOLUMES:
        idx = OUT / f"index-v{vol}.html"
        if not idx.exists() or vol == 27:  # the current volume is still growing: refresh its index
            r = s.get(f"{BASE}/papers/v{vol}/", timeout=60)
            r.raise_for_status()
            idx.write_bytes(r.content)
            time.sleep(delay)
        soup = BeautifulSoup(idx.read_text(errors="replace"), "html.parser")
        links = []
        for dl in soup.select("dl"):
            a = dl.find("a", string=re.compile("abs"))
            if a and a.get("href"):
                links.append(a["href"])
        out = OUT / f"abs-v{vol}.jsonl"
        done = set()
        if out.exists():
            done = {json.loads(l)["path"] for l in out.read_text().splitlines() if json.loads(l).get("status") == 200}
        todo = [h for h in links if h not in done]
        print(f"v{vol}: {len(links)} papers, {len(todo)} to fetch", flush=True)
        with out.open("a") as f:
            for h in todo:
                url = BASE + h if h.startswith("/") else f"{BASE}/papers/v{vol}/{h}"
                rec = {"path": h, "url": url, "fetched_at": now()}
                try:
                    r = s.get(url, timeout=60)
                    rec["status"] = r.status_code
                    if r.ok:
                        rec["html"] = r.text
                except requests.RequestException as ex:
                    rec["status"] = f"error:{type(ex).__name__}"
                f.write(json.dumps(rec) + "\n")
                f.flush()
                time.sleep(delay)
    print("finished", flush=True)


if __name__ == "__main__":
    main(float(sys.argv[sys.argv.index("--delay") + 1]) if "--delay" in sys.argv else 1.0)

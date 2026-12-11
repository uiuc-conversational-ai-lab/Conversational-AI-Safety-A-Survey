"""Fill abstracts missing from a virtual-site export by reading each paper's own page on the venue site
(<host>/virtual/<year>/poster/<id>, element .abstract-text). Used for ICLR 2026 and NeurIPS 2026, whose
exports carry no abstracts.

Resumable: results are appended to data/raw/virtual_pages/<venue>-<year>.jsonl and already-fetched ids are
skipped. Polite: one request per --delay seconds (default 1.0) per run.
Usage: python scripts/fetch_virtual_abstracts.py iclr 2026 [--delay 1.0]
"""
import json, sys, time, datetime, pathlib, re
import requests
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from repro import scope  # noqa: E402  (ROOT must be on sys.path first)

HOSTS = scope.load().virtual_hosts()
HEADERS = {"User-Agent": "ml-safety-papers-literature-study/0.1 (research; contact via repository)"}
SKIP = re.compile(r"blogpost|tmlr|jmlr|journal|ann-stats|annals|mlrc|reproducib|bridging-the-future", re.I)


def main(venue, year, delay):
    src = ROOT / f"data/raw/virtual/{venue}-{year}.json"
    out = ROOT / f"data/raw/virtual_pages/{venue}-{year}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            rec = json.loads(line)
            if rec.get("status") == 200:
                done.add(rec["event_id"])
    events = [e for e in json.loads(src.read_text())["results"]
              if not (e.get("abstract") or "").strip() and e.get("virtualsite_url")
              and e.get("eventtype") == "Poster" and not SKIP.search(e.get("sourceurl") or "")]
    todo = [e for e in events if e["id"] not in done]
    print(f"{venue} {year}: {len(events)} without abstract, {len(done)} done, {len(todo)} to fetch", flush=True)
    s = requests.Session()
    s.headers.update(HEADERS)
    with out.open("a") as f:
        for i, e in enumerate(todo):
            url = HOSTS[venue] + e["virtualsite_url"]
            rec = {"event_id": e["id"], "url": url,
                   "fetched_at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
            for attempt in range(4):
                try:
                    r = s.get(url, timeout=60)
                    rec["status"] = r.status_code
                    if r.status_code == 200:
                        el = BeautifulSoup(r.text, "html.parser").select_one(".abstract-text")
                        rec["abstract"] = el.get_text(" ", strip=True) if el else ""
                        break
                    if r.status_code in (429, 500, 502, 503, 504):
                        time.sleep(30 * (attempt + 1))
                        continue
                    break
                except requests.RequestException as ex:
                    rec["status"] = f"error:{type(ex).__name__}"
                    time.sleep(30 * (attempt + 1))
            f.write(json.dumps(rec) + "\n")
            f.flush()
            if i % 250 == 0:
                print(f"{venue} {year}: {i}/{len(todo)}", flush=True)
            time.sleep(delay)
    print(f"{venue} {year}: finished", flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    delay = float(sys.argv[sys.argv.index("--delay") + 1]) if "--delay" in sys.argv else 1.0
    main(args[0], int(args[1]), delay)

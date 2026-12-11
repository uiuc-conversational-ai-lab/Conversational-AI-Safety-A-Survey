"""Download the PMLR volume bibliographies that ICML's papers come from.

Until now these were the one raw source with no script: the .bib files were fetched by
hand with curl, so a fresh clone could not rebuild data/interim/icml.parquet. The
volumes and their years live in config/scope.toml.

Per volume:
  v<N>.bib        proceedings.mlr.press/v<N>/assets/bib/bibliography.bib   titles + abstracts
  index-v<N>.html proceedings.mlr.press/v<N>/                              PMLR key -> OpenReview id

data/raw/pmlr/SHA256SUMS holds the hashes of the .bib files as first downloaded
(2026-11-24). Every re-download is checked against it and a changed volume is reported
loudly rather than written over, because a PMLR volume that no longer hashes the same
would change paper counts that are already published in counts.csv. New volumes are
appended to it.

Usage: python scripts/download_pmlr.py [--volumes 306,320] [--delay 2] [--force]
       python scripts/download_pmlr.py --check        verify what is on disk, download nothing
"""
import argparse, datetime, hashlib, json, pathlib, sys
from _common import now
import time
import requests

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from repro import scope

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data/raw/pmlr"
BASE = "https://proceedings.mlr.press"
HEADERS = {"User-Agent": "ml-safety-papers-literature-study/0.1 (research; contact via repository)"}


def read_sums():
    path = OUT / "SHA256SUMS"
    if not path.exists():
        return {}
    out = {}
    for line in path.read_text().splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            out[name.strip()] = digest
    return out


def write_sums(sums):
    body = "".join(f"{sums[n]}  {n}\n" for n in sorted(sums, key=lambda s: (len(s), s)))
    (OUT / "SHA256SUMS").write_text(body)


def check_only(volumes, sums):
    bad = 0
    for vol in volumes:
        name = f"v{vol}.bib"
        path = OUT / name
        if not path.exists():
            print(f"  {name}: MISSING on disk (run without --check to download)")
            bad += 1
            continue
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        want = sums.get(name)
        if want is None:
            print(f"  {name}: on disk, no hash recorded")
        elif got == want:
            print(f"  {name}: OK {got[:12]}")
        else:
            print(f"  {name}: CHANGED  recorded {want[:12]}  on disk {got[:12]}")
            bad += 1
    return bad


def main(a):
    sc = scope.load()
    icml = sc.venue("icml")
    volumes = ([int(v) for v in a.volumes.split(",")] if a.volumes
               else [icml.volume_for(y) for y in icml.years if icml.volume_for(y)])
    missing = icml.missing_volumes()
    if missing and not a.volumes:
        print(f"note: no PMLR volume in config/scope.toml for {', '.join(map(str, missing))}; "
              f"look it up at {BASE} and add it under [venues.volumes] for icml.\n")
    sums = read_sums()

    if a.check:
        print(f"Checking {len(volumes)} volumes against SHA256SUMS")
        return 1 if check_only(volumes, sums) else 0

    OUT.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers.update(HEADERS)
    manifest, changed, new = [], [], []
    for vol in volumes:
        for name, url in ((f"v{vol}.bib", f"{BASE}/v{vol}/assets/bib/bibliography.bib"),
                          (f"index-v{vol}.html", f"{BASE}/v{vol}/")):
            dest = OUT / name
            if dest.exists() and not a.force:
                print(f"  {name}: already here, skipped")
                continue
            r = s.get(url, timeout=180)
            time.sleep(a.delay)
            if r.status_code == 404:
                print(f"  {name}: 404, not published at {url}")
                continue
            r.raise_for_status()
            digest = hashlib.sha256(r.content).hexdigest()
            # Only .bib hashes are recorded: the volume index pages are navigation and
            # change as PMLR restyles the site, without the papers changing.
            if name.endswith(".bib"):
                recorded = sums.get(name)
                if recorded and recorded != digest:
                    changed.append(name)
                    print(f"  {name}: CHANGED since 2026-11-24 "
                          f"(recorded {recorded[:12]}, now {digest[:12]}) - NOT written")
                    continue
                if not recorded:
                    new.append(name)
                    sums[name] = digest
            dest.write_bytes(r.content)
            manifest.append({"file": name, "url": url, "bytes": len(r.content),
                             "sha256": digest, "downloaded_at": now()})
            print(f"  {name}: {len(r.content):,} bytes  {digest[:12]}")

    if manifest:
        with (OUT / "MANIFEST.jsonl").open("a") as f:
            for m in manifest:
                f.write(json.dumps(m) + "\n")
        # DOWNLOADED_AT records when this study first collected the volumes and is what
        # build_icml.py stamps on every ICML row as `collected_on`. A later top-up must
        # not move it, or papers collected in 2026-11 would claim a 2027 date; the
        # per-file dates of this run are in MANIFEST.jsonl.
        stamp = OUT / "DOWNLOADED_AT"
        if not stamp.exists():
            stamp.write_text(now() + "\n")
    if new:
        write_sums(sums)
        print(f"\nSHA256SUMS: {len(new)} new volume(s) recorded: {', '.join(new)}")
    if changed:
        print(f"\n{len(changed)} volume(s) no longer match the hash this study used: "
              f"{', '.join(changed)}.\nNothing was overwritten. Decide deliberately "
              f"(decisions.md) before replacing a volume the published counts rest on.")
        return 1
    print(f"\n{len(manifest)} file(s) downloaded.")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--volumes", help="comma-separated volume numbers; default: every ICML volume in scope")
    ap.add_argument("--delay", type=float, default=2.0)
    ap.add_argument("--force", action="store_true", help="re-download files already on disk")
    ap.add_argument("--check", action="store_true", help="verify disk against SHA256SUMS, download nothing")
    sys.exit(main(ap.parse_args()))

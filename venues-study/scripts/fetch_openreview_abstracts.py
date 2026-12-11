"""READ-ONLY: download accepted papers of a conference-year from the OpenReview API v2 (abstracts included), to
fill abstracts missing from the venue's virtual-site export (NeurIPS 2026, ICLR 2026).

Uses the read-only client of download_tmlr_openreview.py (only get_* calls). Credentials come from the
environment variables OPENREVIEW_USERNAME / OPENREVIEW_PASSWORD.
Raw output: data/raw/openreview/<venue>-<year>.jsonl (one note per line, untouched)
Usage: python scripts/fetch_openreview_abstracts.py neurips 2026
"""
import json, sys, datetime, pathlib
import openreview
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from download_tmlr_openreview import ReadOnlyClient

ROOT = pathlib.Path(__file__).resolve().parents[1]
GROUPS = {
    "neurips": ["NeurIPS.cc/{y}/Conference", "NeurIPS.cc/{y}/Evaluations_and_Datasets_Track",
                "NeurIPS.cc/{y}/Datasets_and_Benchmarks_Track", "NeurIPS.cc/{y}/Position_Paper_Track"],
    "iclr": ["ICLR.cc/{y}/Conference"],
}


def main(venue, year):
    client = ReadOnlyClient(openreview.api.OpenReviewClient(baseurl="https://api2.openreview.net"))
    out = ROOT / f"data/raw/openreview/{venue}-{year}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with out.open("w") as f:
        for g in GROUPS[venue]:
            notes = client.get_all_notes(content={"venueid": g.format(y=year)})
            print(g.format(y=year), len(notes), flush=True)
            for note in notes:
                f.write(json.dumps(note.to_json()) + "\n")
                n += 1
    (out.parent / f"{venue}-{year}.DOWNLOADED_AT").write_text(
        datetime.datetime.now(datetime.timezone.utc).isoformat() + f"\nnotes: {n}\n")
    print("total", n)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))

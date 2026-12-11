"""READ-ONLY download of accepted TMLR papers from the OpenReview API (v2), to replace or complete the OpenAlex
source (download_tmlr_openalex.py): OpenAlex lacks about 21% of TMLR abstracts.

Credentials: the environment variables OPENREVIEW_USERNAME and OPENREVIEW_PASSWORD (set in the cloud
environment's settings, never in this repository). The account owner allows READ access only: this script
calls only the client's get_* methods. Never add a post_*, delete_* or any other writing call here.

Raw output: data/raw/tmlr/openreview-tmlr.jsonl (one note per line, untouched)
Usage: python scripts/download_tmlr_openreview.py
"""
import json, os, sys, datetime, pathlib
import openreview

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data/raw/tmlr"
READ_ONLY_METHODS = {"get_all_notes", "get_notes", "get_note", "get_group"}


class ReadOnlyClient:
    """Wraps OpenReviewClient and exposes only the read methods listed above."""

    def __init__(self, client):
        self._c = client

    def __getattr__(self, name):
        if name not in READ_ONLY_METHODS:
            raise PermissionError(f"OpenReview access is read-only; {name} is not allowed")
        return getattr(self._c, name)


def main():
    if not (os.environ.get("OPENREVIEW_USERNAME") and os.environ.get("OPENREVIEW_PASSWORD")):
        sys.exit("Set OPENREVIEW_USERNAME and OPENREVIEW_PASSWORD in the environment settings first.")
    client = ReadOnlyClient(openreview.api.OpenReviewClient(baseurl="https://api2.openreview.net"))
    OUT.mkdir(parents=True, exist_ok=True)
    notes = client.get_all_notes(content={"venueid": "TMLR"})  # accepted papers carry venueid TMLR
    path = OUT / "openreview-tmlr.jsonl"
    with path.open("w") as f:
        for n in notes:
            f.write(json.dumps(n.to_json()) + "\n")
    (OUT / "OPENREVIEW_DOWNLOADED_AT").write_text(
        datetime.datetime.now(datetime.timezone.utc).isoformat() + f"\naccepted notes: {len(notes)}\n")
    print("accepted TMLR notes:", len(notes))


if __name__ == "__main__":
    main()

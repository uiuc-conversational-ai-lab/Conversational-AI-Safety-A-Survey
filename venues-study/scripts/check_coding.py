"""Check the finished coding step against the invariants it must satisfy, and write data/db/checks_coding.json.

Written 2026-11-27, after both venue families were coded, because the step's guarantees had only ever been
checked by reading the printed output of each script once. Every check here is a statement that must hold no
matter how the tables were rebuilt:

  1 coverage      the coded papers are EXACTLY the CORE+PARTIAL keyword matches of that family's screening
                  table: nothing coded that was not selected, nothing selected that was not coded
  2 passes        both passes coded every paper, once each, and the third pass covers every disputed paper
  3 finality      final_level / final_type / final_span are filled for every in+uncertain paper, the
                  `out` group is never adjudicated, and `adjudicated` marks exactly the disputed
                  in+uncertain papers. (An `out` row can still carry final_* where both passes
                  happened to agree; it is the adjudication, not the column, that excludes it.)
  4 identity      every coded paper_id is in that family's papers table, and no paper_id is duplicated
  5 families      the two families do not overlap, and codes_all.parquet is exactly their concatenation
  6 one prompt    every coding run of both families used the same prompt sha256, and every third pass used
                  the same adjudication prompt sha256 - the comparability the NLP venues were added for
  7 responses     every request of every run has a saved HTTP 200 response

Exit status 1 if any check fails. Usage: python scripts/check_coding.py
"""
import json, pathlib, sys
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
FAMILIES = {
    "ML":  {"codes": "data/db/codes.parquet", "papers": "data/db/papers.parquet",
            "screening": "data/db/screening.parquet",
            "passes": {"A": ["coding_passA", "coding_ml_new_A"], "B": ["coding_passB", "coding_ml_new_B"]},
            "third": ["adjudicate_v1", "adjudicate_ml_v2"]},
    "NLP": {"codes": "data/db/codes_nlp.parquet", "papers": "data/db/papers_nlp.parquet",
            "screening": "data/db/screening_nlp.parquet",
            "passes": {"A": ["coding_nlp_A"], "B": ["coding_nlp_B"]},
            "third": ["adjudicate_nlp_v1"]},
}
results = []


def check(name, ok, detail=""):
    results.append({"check": name, "ok": bool(ok), "detail": detail})
    print(f"  {'PASS' if ok else 'FAIL'}  {name}" + (f"   {detail}" if detail else ""))
    return ok


def parsed_ids(run):
    f = ROOT / "runs" / run / "parsed.jsonl"
    return [json.loads(l)["paper_id"] for l in f.read_text().splitlines()] if f.exists() else []


def saved_200(run):
    f = ROOT / "runs" / run / "results-main.jsonl"
    ids = set()
    for name in ("results-main.jsonl", "results-retry.jsonl"):
        g = ROOT / "runs" / run / name
        if g.exists():
            for line in g.read_text().splitlines():
                r = json.loads(line)
                if r.get("status") == 200:
                    ids.add(r["custom_id"])
    return ids


def requested_ids(run):
    f = ROOT / "runs" / run / "requests.jsonl"
    return {json.loads(l)["custom_id"] for l in f.read_text().splitlines()} if f.exists() else set()


for fam, cfg in FAMILIES.items():
    print(f"\n=== {fam} ===")
    codes = pd.read_parquet(ROOT / cfg["codes"])
    coded = set(codes.paper_id)

    scr = pd.read_parquet(ROOT / cfg["screening"], columns=["paper_id", "source", "label"])
    selected = set(scr[(scr.source == "matches") & (scr.label.isin(["CORE", "PARTIAL"]))].paper_id)
    check(f"{fam} 1 coverage: coded == CORE+PARTIAL matches ({len(selected):,})",
          coded == selected,
          f"coded {len(coded):,}" + (f"; not coded {len(selected - coded)}; "
          f"coded but not selected {len(coded - selected)}" if coded != selected else ""))

    for p, runs in cfg["passes"].items():
        ids = [i for r in runs for i in parsed_ids(r)]
        check(f"{fam} 2 pass {p}: one valid code per paper",
              len(ids) == len(coded) and set(ids) == coded,
              f"{len(ids):,} codes, {len(set(ids)):,} distinct")

    third = [i for r in cfg["third"] for i in parsed_ids(r)]
    disputed = set(codes[codes.scope_group.isin(["in", "uncertain"]) & codes.disagree].paper_id)
    check(f"{fam} 2 third pass covers every disputed in+uncertain paper ({len(disputed)})",
          set(third) >= disputed and len(third) == len(set(third)),
          f"{len(third)} adjudicated; missing {len(disputed - set(third))}")

    inunc = codes[codes.scope_group.isin(["in", "uncertain"])]
    out = codes[codes.scope_group == "out"]
    check(f"{fam} 3 finality: final_* filled for all {len(inunc):,} in+uncertain papers",
          all(inunc[f"final_{f}"].notna().all() for f in ("level", "type", "span")),
          ", ".join(f"final_{f} null {int(inunc[f'final_{f}'].isna().sum())}"
                    for f in ("level", "type", "span")))
    check(f"{fam} 3 the `out` group is not adjudicated ({len(out)} papers)",
          not out.adjudicated.any(), f"{int(out.adjudicated.sum())} adjudicated")
    check(f"{fam} 3 `adjudicated` marks exactly the disputed in+uncertain papers",
          set(codes[codes.adjudicated].paper_id) == disputed,
          f"{int(codes.adjudicated.sum())} marked, {len(disputed)} disputed")

    papers = set(pd.read_parquet(ROOT / cfg["papers"], columns=["paper_id"]).paper_id)
    check(f"{fam} 4 every coded paper_id is in {pathlib.Path(cfg['papers']).name}",
          coded <= papers, f"{len(coded - papers)} unknown")
    check(f"{fam} 4 no duplicate paper_id in the codes table",
          not codes.paper_id.duplicated().any(),
          f"{int(codes.paper_id.duplicated().sum())} duplicated")

    for run in [r for rs in cfg["passes"].values() for r in rs] + cfg["third"]:
        req, got = requested_ids(run), saved_200(run)
        check(f"{fam} 7 runs/{run}: every request has an HTTP 200 response",
              req and req <= got, f"{len(req):,} requested, {len(req & got):,} answered")

print("\n=== both families ===")
ml = pd.read_parquet(ROOT / FAMILIES["ML"]["codes"], columns=["paper_id"])
nlp = pd.read_parquet(ROOT / FAMILIES["NLP"]["codes"], columns=["paper_id"])
check("5 the two families do not overlap", not (set(ml.paper_id) & set(nlp.paper_id)),
      f"{len(set(ml.paper_id) & set(nlp.paper_id))} shared")
allp = ROOT / "data/db/codes_all.parquet"
if allp.exists():
    a = pd.read_parquet(allp, columns=["paper_id", "family"])
    check("5 codes_all.parquet is exactly the two tables concatenated",
          len(a) == len(ml) + len(nlp)
          and set(a[a.family == "ML"].paper_id) == set(ml.paper_id)
          and set(a[a.family == "NLP"].paper_id) == set(nlp.paper_id),
          f"{len(a):,} rows = {len(ml):,} ML + {len(nlp):,} NLP")
else:
    check("5 codes_all.parquet exists", False, "run scripts/build_codes_all.py")

shas = {}
for fam, cfg in FAMILIES.items():
    for kind, runs in (("coding", [r for rs in cfg["passes"].values() for r in rs]),
                       ("third", cfg["third"])):
        for r in runs:
            c = json.loads((ROOT / "runs" / r / "config.json").read_text())
            shas.setdefault(kind, {})[r] = (c.get("prompt"), c.get("prompt_sha256"))
for kind, d in shas.items():
    uniq = set(d.values())
    check(f"6 one {kind} prompt across both families", len(uniq) == 1,
          "; ".join(f"{p} {s[:12]}" for p, s in uniq) + f"  ({len(d)} runs)")

failed = [r for r in results if not r["ok"]]
(ROOT / "data/db/checks_coding.json").write_text(json.dumps(
    {"checks": results, "passed": len(results) - len(failed), "failed": len(failed)}, indent=2) + "\n")
print(f"\n{len(results) - len(failed)} of {len(results)} checks passed -> data/db/checks_coding.json")
if failed:
    print("FAILED: " + "; ".join(r["check"] for r in failed))
    sys.exit(1)

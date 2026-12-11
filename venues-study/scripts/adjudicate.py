"""Step 3 third pass: adjudicate the A/B disagreements (INSTRUCTIONS_ML.md Section 7, Prompt 4).

Only papers in scope_group "in" or "uncertain" whose two passes differ on level, type or span. The "out"
group is not adjudicated: both passes called those papers out of scope, so their codes are never analysed.

Prompt 4 as the instructions define it: Section 6 pasted word for word, the paper, and both passes' objects,
returning "the same fields as the coding prompt, plus adjudication_notes". Only the disputed fields are taken
from the answer; every field the two passes already agreed on keeps the agreed value. in_scope is never
disputed here, so the prompt is told to copy it rather than re-decide it (Section 4 is not pasted in).

Subcommands:
  prepare --run NAME --codes data/db/codes.parquet --model MODEL [--effort medium]
          [--papers data/db/papers.parquet] [--exclude-run RUN[,RUN2]] [--redo]
          writes runs/NAME/{requests.jsonl,config.json,disputed.csv}; sends nothing.
          --papers must name the table the coded papers come from: the NLP family's text is in
          data/db/papers_nlp.parquet, and prepare stops rather than drop a paper it cannot find.
          Papers an earlier third pass already settled are skipped: those the codes table marks
          `adjudicated`, plus those coded by any --exclude-run (use it when the codes table was rebuilt
          and so carries no such column). --redo sends them again.
  merge   --run NAME[,NAME2] --codes data/db/codes.parquet
          writes final_level, final_type, final_span and adjudicated into the codes table.
          A final_* column is filled for EVERY row: the agreed value where the passes agreed, the
          adjudicator's value where they did not, and left null only where adjudication is missing.

Between the two, send and check it with the coding runner, which this run directory is shaped for:
  python scripts/coding.py run      --run NAME --confirm
  python scripts/coding.py validate --run NAME
"""
import hashlib, json, pathlib, sys, datetime
import pandas as pd
from _common import now

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIELDS = ("level", "type", "span")


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def build_prompt():
    """Prompt 4: the frozen SYSTEM text from Section 7, then Section 6 word for word, then T5."""
    import make_code_prompt as mk
    doc = (ROOT / "INSTRUCTIONS_ML.md").read_text()
    tmpl = doc.split("### Prompt 4: adjudication (only for A/B disagreements)")[1].split("```")[1].strip("\n")
    head = tmpl.split("<paste Section 6>")[0].replace("SYSTEM\n", "").strip()
    codebook = "### D1. Level" + doc.split("### D1. Level")[1].split("## 7.")[0].rstrip()
    codebook = codebook.replace("**", "").replace("\\[ML\\]", "[ML]")
    extra = """
Only level, type and span are in dispute. For every other field, copy the value the two passes agree on; where
they differ, copy pass A's. Do not re-decide in_scope or scope_rule: copy them the same way.
adjudication_notes: one line per disputed field, "field: reason", 20 words or fewer each.
The evidence must be a verbatim quote of 25 words or fewer from the text provided.
"""
    text = "\n\n".join([head, codebook, mk.NEW_TYPE_RULE.strip(), mk.NEW_FIELDS.strip(),
                        extra.strip(), mk.OUT_JSON_V2.strip().replace(
                            '"confidence": "high|medium|low"}',
                            '"confidence": "high|medium|low",\n "adjudication_notes": "field: reason"}')])
    return text, hashlib.sha256(text.encode()).hexdigest()


def make_schema():
    """code_v2 plus adjudication_notes."""
    s = json.loads((ROOT / "schemas/code_v2.json").read_text())
    s["title"] = "adjudicate_ml_v1 response: one object per disputed paper"
    s["properties"]["adjudication_notes"] = {"type": "string"}
    s["required"] = list(s["required"]) + ["adjudication_notes"]
    return s


def prepare():
    run = arg("--run") or sys.exit("--run NAME is required")
    model = arg("--model") or sys.exit("--model MODEL is required")
    d = ROOT / "runs" / run
    d.mkdir(parents=True, exist_ok=True)
    codes = pd.read_parquet(ROOT / arg("--codes", "data/db/codes.parquet"))
    papers = pd.read_parquet(ROOT / arg("--papers", "data/db/papers.parquet"),
                             columns=["paper_id", "title", "abstract"])
    disputed = codes[codes.scope_group.isin(["in", "uncertain"]) & codes.disagree]
    # A table that grew (the 134 ML papers added on 2026-11-27) is adjudicated in a second run: without
    # this, prepare would re-send and re-charge for every paper the first run already settled.
    settled = set()
    if "adjudicated" in codes.columns and "--redo" not in sys.argv:
        settled |= set(disputed[disputed.adjudicated.fillna(False).astype(bool)].paper_id)
    # A rebuilt codes table carries no `adjudicated` column (build_codes.py writes it fresh), so the
    # earlier third pass is named directly: --exclude-run adjudicate_v1.
    for r in (arg("--exclude-run") or "").split(","):
        if not r.strip():
            continue
        f = ROOT / "runs" / r.strip() / "parsed.jsonl"
        if not f.exists():
            sys.exit(f"--exclude-run: no parsed.jsonl in runs/{r.strip()}")
        settled |= {json.loads(l)["paper_id"] for l in f.read_text().splitlines()}
    if settled and "--redo" not in sys.argv:
        before = len(disputed)
        disputed = disputed[~disputed.paper_id.isin(settled)]
        if before != len(disputed):
            print(f"{before - len(disputed)} papers were adjudicated by an earlier run and are skipped "
                  f"(--redo to send them again); {len(disputed)} left")
    sel = disputed.merge(papers, on="paper_id")
    # An inner merge drops any paper whose text is in another table (the NLP family lives in
    # papers_nlp.parquet), which would adjudicate nothing and look like "nothing to adjudicate".
    # Section 10: a paper is never lost silently.
    if len(sel) != len(disputed):
        missing = sorted(set(disputed.paper_id) - set(sel.paper_id))
        sys.exit(f"{len(missing)} of {len(disputed)} disputed papers are not in the papers table "
                 f"(e.g. {missing[:3]}): pass --papers for the right family")
    if sel.empty:
        sys.exit("nothing to adjudicate")
    system, sha = build_prompt()
    (ROOT / "prompts/adjudicate_ml_v1.txt").write_text("SYSTEM\n" + system + "\nUSER\n{paper, pass_A, pass_B}\n")
    schema = make_schema()
    (ROOT / "schemas/adjudicate.json").write_text(json.dumps(schema, indent=2) + "\n")

    def obj(r, p):
        out = {}
        for f in ("in_scope", "scope_rule", "level", "type", "span", "topics", "topics_other",
                  "mitigation_stage", "system_type", "failure_source", "domain", "modality", "language",
                  "reason", "evidence", "confidence"):
            v = r.get(f"{f}_{p}")
            if hasattr(v, "tolist"):
                v = v.tolist()
            out[f] = None if (v is None or (isinstance(v, float) and v != v)) else v
        return out

    reqs, rows = [], []
    for _, r in sel.iterrows():
        disputed = [f for f in FIELDS if pd.isna(r[f])]
        user = {"paper": {"paper_id": r.paper_id, "title": str(r.title or ""),
                          "abstract": str(r.abstract or ""), "introduction": "", "setup": ""},
                "disputed_fields": disputed, "pass_A": obj(r, "A"), "pass_B": obj(r, "B")}
        reqs.append({"custom_id": r.paper_id, "abstract_only": True,
                     "params": {"model": model, "reasoning_effort": arg("--effort", "medium"),
                                "messages": [{"role": "system", "content": system},
                                             {"role": "user", "content": json.dumps(user, ensure_ascii=False)}]}})
        rows.append({"paper_id": r.paper_id, "scope_group": r.scope_group,
                     "disputed": ";".join(disputed),
                     **{f"{f}_{p}": r[f"{f}_{p}"] for f in FIELDS for p in "AB"}})
    with (d / "requests.jsonl").open("w") as f:
        for q in reqs:
            f.write(json.dumps(q, ensure_ascii=False) + "\n")
    pd.DataFrame(rows).to_csv(d / "disputed.csv", index=False)
    (d / "config.json").write_text(json.dumps(
        {"run": run, "step": "adjudication", "pass": "C", "set": "in+uncertain disagreements",
         "model": model, "effort": arg("--effort", "medium"), "papers_per_request": 1,
         "prompt": "adjudicate_ml_v1.txt", "prompt_sha256": sha, "schema": "adjudicate.json",
         "requests": len(reqs), "abstract_only": len(reqs), "prepared_at": now()}, indent=2) + "\n")
    print(f"{len(reqs)} papers to adjudicate "
          + ", ".join(f"{g} {int((sel.scope_group == g).sum())}" for g in ("in", "uncertain")))
    print("disputed fields: " + ", ".join(f"{f} {sum(1 for r in rows if f in r['disputed'])}" for f in FIELDS))
    print(f"prompt adjudicate_ml_v1.txt sha256 {sha[:12]}; nothing sent.")
    print(f"next: python scripts/coding.py run --run {run} --confirm")


def merge():
    run = arg("--run") or sys.exit("--run NAME is required")
    cpath = ROOT / arg("--codes", "data/db/codes.parquet")
    codes = pd.read_parquet(cpath)
    # --run takes several runs, comma-separated: a codes table adjudicated in two passes (the first run,
    # then the papers added later) must be merged from BOTH, or the first run's rows lose their final_*.
    adj = {}
    for r in run.split(","):
        f = ROOT / "runs" / r.strip() / "parsed.jsonl"
        if not f.exists():
            sys.exit(f"no parsed.jsonl in runs/{r.strip()}: run coding.py validate first")
        n0 = len(adj)
        for line in f.read_text().splitlines():
            o = json.loads(line)
            adj[o["paper_id"]] = o
        print(f"{len(adj) - n0} adjudicated papers from runs/{r.strip()}")
    need = set(codes[codes.scope_group.isin(["in", "uncertain"]) & codes.disagree].paper_id)
    missing = sorted(need - set(adj))
    notes, flags = [], []
    for fl in FIELDS:
        vals = []
        for _, r in codes.iterrows():
            if pd.notna(r[fl]):
                vals.append(r[fl])                       # the two passes agreed
            elif r.paper_id in adj and r.paper_id in need:
                vals.append(adj[r.paper_id].get(fl))     # adjudicated
            else:
                vals.append(None)                        # out group, or adjudication missing
        codes[f"final_{fl}"] = vals
    codes["adjudicated"] = [p in adj and p in need for p in codes.paper_id]
    codes["adjudication_notes"] = [adj.get(p, {}).get("adjudication_notes", "") if p in need else ""
                                   for p in codes.paper_id]
    codes.to_parquet(cpath, index=False)
    print(f"wrote final_level, final_type, final_span and adjudicated into {cpath.relative_to(ROOT)}")
    print(f"  adjudicated rows: {int(codes.adjudicated.sum())} of {len(need)} that needed it"
          + (f"; MISSING {len(missing)}: {missing[:5]}" if missing else ""))
    for fl in FIELDS:
        nn = int(codes[f"final_{fl}"].notna().sum())
        agreed = int(codes[fl].notna().sum())
        inunc = codes[codes.scope_group.isin(["in", "uncertain"])]
        print(f"  final_{fl:5} filled {nn} of {len(codes)} rows "
              f"({agreed} agreed + {nn - agreed} adjudicated); "
              f"in+uncertain still null: {int(inunc[f'final_{fl}'].isna().sum())}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"prepare": prepare, "merge": merge}.get(cmd, lambda: sys.exit(__doc__))()

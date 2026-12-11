"""Step 2 screening table (INSTRUCTIONS_ML.md Sections 5 and 11), rebuilt from validated screening runs.

    python scripts/build_screening.py [--runs RUN[,RUN...]]

Default runs: every run recorded for that family under [runs.<family>] in config/scope.toml - for ML the
2024-2026 keyword matches and recall audit, the two v1b rescreens, and the 2020-2023 screening with its
retry and the fix160 recovery. Pass --runs RUN[,RUN...] to override.
A rescreen run (config rescreen_of) only fills papers that its source run left unscreened; `prompt` says which
prompt version labeled each paper.
Reads runs/<run>/parsed.jsonl and config.json (written by `screen.py validate`) and requests.jsonl (to list papers
whose request has no valid result: they are kept with screened = False and an empty label, never guessed).

Human overrides come from overrides.csv (paper_id, field, old, new, who, why; Section 11), rows with field = label.
The model's label stays in label_model; `label` is the override if there is one, else the model's label.

Outputs
  data/db/screening.parquet, data/db/screening.csv   one row per screened paper (no abstracts)
  data/db/screening_summary.csv                      papers per source, venue, year and label
  data/interim/sheet_screening.csv                   columns for the shared Sheet's Screening tab
"""
import json, sys, pathlib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from repro import scope  # noqa: E402  (ROOT must be on sys.path first)

LABELS = ["CORE", "PARTIAL", "OUT"]
# --family nlp builds the NLP venue family's table from papers_nlp/prefilter_nlp into screening_nlp.*
# (2026-11-26). The two families never share a table, so every ML number stays as it was.
FAMILY_PATHS = {"ml": ("data/db/papers.parquet", "data/db/prefilter.parquet", "screening"),
                "nlp": ("data/db/papers_nlp.parquet", "data/db/prefilter_nlp.parquet", "screening_nlp")}


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def load_run(run):
    d = ROOT / "runs" / run
    cfg = json.loads((d / "config.json").read_text())
    if not (d / "parsed.jsonl").exists():
        sys.exit(f"{d}/parsed.jsonl missing: run `screen.py validate --run {run}` first")
    parsed = pd.read_json(d / "parsed.jsonl", lines=True, dtype={"paper_id": str})
    sent = pd.DataFrame([{"paper_id": p, "request": json.loads(l)["custom_id"]}
                         for l in (d / "requests.jsonl").read_text().splitlines()
                         for p in json.loads(l)["paper_ids"]])
    df = sent.merge(parsed.rename(columns={"label": "label_model", "custom_id": "result_id"}),
                    on="paper_id", how="left")
    df["screened"] = df.label_model.notna()
    df["source"], df["run"] = cfg["set"].replace("rescreen of ", ""), run
    df["rescreen_of"] = cfg.get("rescreen_of")
    df["model"], df["prompt"] = cfg["model"], cfg["prompt"]
    df["effort"], df["prompt_sha256"] = cfg["effort"], cfg["prompt_sha256"]
    return df


PAPERS, PREFILTER, STEM = FAMILY_PATHS["ml"]


def main():
    global PAPERS, PREFILTER, STEM
    fam = arg("--family", "ml")
    if fam not in FAMILY_PATHS:
        sys.exit("--family ml|nlp")
    PAPERS, PREFILTER, STEM = FAMILY_PATHS[fam]
    # Every run that built the committed table, from config/scope.toml. Omitting one
    # drops its papers from the rebuilt table silently, with no error.
    default_runs = scope.load().runs_for(fam, "screening")
    if not default_runs:
        sys.exit(f"no screening runs recorded for family {fam!r} in config/scope.toml; "
                 f"pass --runs RUN[,RUN...]")
    runs = arg("--runs", ",".join(default_runs)).split(",")
    s = pd.concat([load_run(r) for r in runs], ignore_index=True)
    in_runs = s.groupby("paper_id").run.agg(set)
    # A rescreen was sent for the requests its source run failed. Since 2026-11-26 the paper_id repair in
    # screen.py recovers some of those source requests from their saved responses, so the same paper can now
    # be screened in both. That overlap is no longer an error: the SOURCE run wins, because it is the primary
    # screening instrument (prompt screen_ml_v1) and the rescreen (v1b) only ever existed as a fallback.
    drop = []
    for r in s.rescreen_of.dropna().unique():
        covered = set(s[s.rescreen_of == r].paper_id)
        done_in_src = set(s[(s.run == r) & s.screened & s.paper_id.isin(covered)].paper_id)
        if done_in_src:
            print(f"rescreen of {r}: {len(done_in_src)} papers are now screened in the source run too "
                  f"(the paper_id repair recovered them); keeping the source run's label")
            drop += list(s[(s.rescreen_of == r) & s.paper_id.isin(done_in_src)].index)
    if drop:
        s = s.drop(index=drop)
    # keep one row per paper: a screened row if there is one, else the latest attempt
    s["_rank"] = s.screened.astype(int) * 2 + s.rescreen_of.notna().astype(int)
    s = s.sort_values("_rank", kind="stable").drop_duplicates("paper_id", keep="last").drop(columns="_rank")
    if s.paper_id.map(in_runs).map(lambda x: len(x) > 1 and not any(
            r in x for r in s.rescreen_of.dropna())).any():
        sys.exit("a paper appears in two runs that are not a run and its rescreen")
    s["attempted_in"] = s.paper_id.map(lambda p: ",".join(sorted(in_runs[p])))

    papers = pd.read_parquet(ROOT / PAPERS,
                             columns=["paper_id", "venue", "year", "track", "title", "url"])
    kw = pd.read_parquet(ROOT / PREFILTER,
                         columns=["paper_id", "kw_version", "kw_match", "kw_strong"])
    s = s.merge(papers, on="paper_id", how="left").merge(kw, on="paper_id", how="left")
    if s.venue.isna().any():
        sys.exit(f"{s.venue.isna().sum()} screened paper_ids are not in {PAPERS}")

    s["override_label"] = s["override_by"] = s["override_why"] = None
    ov_path = ROOT / "overrides.csv"
    if ov_path.exists():
        ov = pd.read_csv(ov_path, dtype=str)
        ov = ov[ov.field == "label"].drop_duplicates("paper_id", keep="last").set_index("paper_id")
        bad = set(ov.index) - set(s.paper_id)
        if bad:
            sys.exit(f"overrides.csv names papers that were not screened: {sorted(bad)[:5]}")
        if not ov.new.isin(LABELS).all():
            sys.exit("overrides.csv: label overrides must be CORE, PARTIAL or OUT")
        m = s.paper_id.isin(ov.index)
        s.loc[m, "override_label"] = s.loc[m, "paper_id"].map(ov.new)
        s.loc[m, "override_by"] = s.loc[m, "paper_id"].map(ov.who)
        s.loc[m, "override_why"] = s.loc[m, "paper_id"].map(ov.why)
    s["label"] = s.override_label.fillna(s.label_model)

    order = {l: i for i, l in enumerate(LABELS)}
    s = s.assign(_o=s.label.map(order).fillna(len(LABELS))).sort_values(
        ["_o", "venue", "year", "track", "paper_id"]).drop(columns="_o")
    cols = ["paper_id", "venue", "year", "track", "title", "url", "source", "kw_version", "kw_match", "kw_strong",
            "screened", "label", "label_model", "rule", "reason", "confidence",
            "override_label", "override_by", "override_why",
            "model", "effort", "prompt", "prompt_sha256", "run", "request", "result_id", "attempted_in"]
    s = s[cols].reset_index(drop=True)
    s.to_parquet(ROOT / f"data/db/{STEM}.parquet", index=False)
    s.to_csv(ROOT / f"data/db/{STEM}.csv", index=False)

    summ = (s.assign(label=s.label.fillna("not screened"))
            .groupby(["source", "venue", "year", "label"]).size().unstack("label", fill_value=0).reset_index())
    for c in LABELS + ["not screened"]:
        if c not in summ:
            summ[c] = 0
    summ["total"] = summ[LABELS + ["not screened"]].sum(axis=1)
    summ = summ[["source", "venue", "year"] + LABELS + ["not screened", "total"]]
    summ.to_csv(ROOT / f"data/db/{STEM}_summary.csv", index=False)

    (ROOT / "data/interim").mkdir(exist_ok=True)
    sheet = s.assign(label=s.label.fillna("not screened"))[
        ["label", "confidence", "rule", "reason", "venue", "year", "track", "title", "url", "source", "kw_match",
         "prompt", "override_by", "override_why", "paper_id"]]
    sheet.to_csv(ROOT / f"data/interim/sheet_{STEM}.csv", index=False)

    print(f"{len(s)} papers in {len(runs)} runs; {s.screened.sum()} screened, {(~s.screened).sum()} not screened")
    print(s.groupby("source").label.value_counts(dropna=False).unstack(fill_value=0).to_string())


if __name__ == "__main__":
    main()

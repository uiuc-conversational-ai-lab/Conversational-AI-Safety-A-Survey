"""Step 4 (Section 8): draw the human-agreement sample and build the blind annotation panels.

Section 8 fixes the design, so this is a stratified draw, random inside every stratum, not a flat
random 200:

  160 papers Claude included, by Claude's primary level (`final_level`, after the third pass)
      utterance 40 | interaction 30 | trajectory 30 | relationship 25 | agency 30 | cross_level 5
      spread across venues and years, and with the [ML] extras: at least 15 journal papers
      (JMLR + TMLR) and at least 15 coded under R27-R32 or with span = synthetic_or_model_only
   40 papers Claude labelled OUT, from the keyword matches: 20 random, 20 borderline (screening
      confidence medium or low), with at least 10 RL or theory papers ([ML])
   20 calibration papers on top, disjoint from the 200, in the same proportions

Everything is drawn with one seed, so the draw is reproducible and auditable.

Outputs, in annotation/ (Section 10's deliverable folder):
  sample_200.csv, calibration_20.csv   the sample WITH Claude's codes - the key, for the study team
  order_<annotator>.csv                the order each annotator sees
  panel_<annotator>.html               one blind panel per annotator, a different random order each
  panel_calibration.html               the 20 calibration papers, same panel
  sample_summary.md                    strata, quota checks, seeds and inputs

The panels are BLIND by construction: their payload carries paper_id, title, abstract, venue, year
and track and nothing else (Section 8.1). A panel is a single file that runs offline in a browser and
keeps answers in that browser's localStorage; Export writes one CSV or JSON per annotator.

Usage: python scripts/sample_agreement.py [--family ml|nlp] [--seed 20261128] [--annotators 5]
"""
import argparse, hashlib, html, json, pathlib, re, sys
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "annotation"
SEED = 20261128

FAMILY = {
    "ml":  ("data/db/papers.parquet", "data/db/screening.parquet", "data/db/codes.parquet"),
    "nlp": ("data/db/papers_nlp.parquet", "data/db/screening_nlp.parquet", "data/db/codes_nlp.parquet"),
}
LEVEL_QUOTA = {"utterance": 40, "interaction": 30, "trajectory": 30,
               "relationship": 25, "agency": 30, "cross_level": 5}
CALIB_QUOTA = {"utterance": 4, "interaction": 3, "trajectory": 3,
               "relationship": 2, "agency": 3, "cross_level": 1}
OUT_RANDOM, OUT_BORDERLINE = 20, 20
CALIB_OUT_RANDOM, CALIB_OUT_BORDERLINE = 2, 2
MIN_JOURNAL, MIN_NEW_RULES, MIN_RL_THEORY = 15, 15, 10
NEW_RULES = [f"R{i}" for i in range(27, 33)]

# [ML] "at least 10 RL or theory papers, the main ML source of borderline cases" (Section 8). The
# instructions do not define the set, so this is a transparent title+abstract heuristic, recorded per
# paper in the key file (`rl_or_theory_terms`) so a person can check what it caught. Logged in
# decisions.md.
RL_THEORY_TERMS = [
    r"reinforcement learning", r"\bRL\b", r"\bMDP\b", r"markov decision", r"\bbandit",
    r"policy gradient", r"\bQ-learning\b", r"actor[- ]critic", r"\boff-policy\b",
    r"\btheorem\b", r"\blemma\b", r"\bproof\b", r"we prove\b", r"\bconverge",
    r"sample complexity", r"\bPAC\b", r"regret bound", r"\bminimax\b",
    r"generalization bound", r"\bupper bound\b", r"\blower bound\b",
]

# Fields the panel may show. Anything else - above all Claude's codes - must never reach a panel.
PANEL_FIELDS = ["paper_id", "title", "abstract", "venue", "year", "track"]


# ---------------------------------------------------------------------------- sampling helpers
def spread_pick(df, n, rng, cells=("venue", "year")):
    """Pick n rows, spread as evenly as Section 8 asks across (venue, year): round-robin over the
    cells, each cell's own papers in a seeded random order."""
    if n <= 0 or df.empty:
        return df.iloc[:0]
    if n >= len(df):
        return df.copy()
    pools = {}
    for key, g in df.groupby(list(cells), sort=True):
        idx = g.index.to_numpy()
        pools[key] = list(idx[rng.permutation(len(idx))])
    picked = []
    while len(picked) < n and pools:
        order = list(pools)
        for k in [order[i] for i in rng.permutation(len(order))]:
            if len(picked) == n:
                break
            picked.append(pools[k].pop())
            if not pools[k]:
                del pools[k]
    return df.loc[picked]


def repair_quota(picked, frame, need, flag, rng, stratum_col, log, what):
    """Swap papers in `picked` until at least `need` of them satisfy `flag`, never changing how many
    papers each stratum contributes: a candidate only ever replaces a paper of its own stratum that
    satisfies no quota flag."""
    have = int(picked[flag].sum())
    if have >= need:
        return picked, have
    pool = frame[frame[flag] & ~frame.index.isin(picked.index)]
    pool = pool.iloc[rng.permutation(len(pool))]
    other_flags = [c for c in ("q_journal", "q_new_rules", "q_rl_theory") if c in picked.columns and c != flag]
    for cand in pool.itertuples():
        if have >= need:
            break
        same = picked[picked[stratum_col] == getattr(cand, stratum_col)]
        victims = same[~same[flag]]
        for c in other_flags:                      # never undo another quota
            victims = victims[~victims[c]]
        if victims.empty:
            continue
        victim = victims.index[rng.integers(len(victims))]
        log.append(f"{what}: swapped in {cand.Index} for {victim} "
                   f"(stratum {getattr(cand, stratum_col)})")
        picked = pd.concat([picked.drop(index=victim), frame.loc[[cand.Index]]])
        have = int(picked[flag].sum())
    return picked, have


# ---------------------------------------------------------------------------- the draw
def build_frames(family):
    papers_f, screen_f, codes_f = FAMILY[family]
    papers = pd.read_parquet(ROOT / papers_f,
                             columns=["paper_id", "venue", "year", "track", "title", "abstract", "url"])
    screen = pd.read_parquet(ROOT / screen_f,
                             columns=["paper_id", "label", "confidence", "rule", "kw_match", "kw_strong"])
    codes = pd.read_parquet(ROOT / codes_f)

    text = (papers.title.fillna("") + " " + papers.abstract.fillna(""))
    hits = text.apply(lambda t: [p for p in RL_THEORY_TERMS if re.search(p, t, re.I)])
    papers = papers.assign(rl_or_theory_terms=hits.apply(lambda h: "; ".join(h)),
                           q_rl_theory=hits.apply(bool))

    keep = ["paper_id", "scope_group", "final_level", "final_type", "final_span", "topics",
            "mitigation_stage", "system_type", "failure_source", "domain", "modality", "language",
            "scope_rule", "scope_rule_A", "scope_rule_B", "confidence_A", "confidence_B",
            "disagree_fields", "adjudicated"]
    codes = codes[[c for c in keep if c in codes.columns]]

    # Frame A: papers Claude included and gave a level - scope_group in / uncertain, i.e. every paper
    # with a settled final_level (check_coding.py invariant). scope_group travels with the paper, so
    # the agreement study can be read on `in` alone or on `in + uncertain`.
    inc = (codes[codes.scope_group.isin(["in", "uncertain"])]
           .merge(papers, on="paper_id", how="left")
           .merge(screen, on="paper_id", how="left", suffixes=("", "_screen")))
    inc["q_journal"] = inc.venue.isin(["JMLR", "TMLR"])
    inc["q_new_rules"] = (inc.scope_rule_A.isin(NEW_RULES) | inc.scope_rule_B.isin(NEW_RULES)
                          | inc.final_span.eq("synthetic_or_model_only"))
    inc["stratum"] = "included:" + inc.final_level
    inc = inc.set_index("paper_id", drop=False)

    # Frame B: Claude's OUT labels, from the keyword matches (Section 8)
    out = (screen[(screen.label == "OUT") & (screen.kw_match.fillna(False))]
           .merge(papers, on="paper_id", how="left"))
    out["q_journal"] = out.venue.isin(["JMLR", "TMLR"])
    out["q_new_rules"] = False
    out["borderline"] = out.confidence.isin(["medium", "low"])
    out = out.set_index("paper_id", drop=False)
    return papers, screen, codes, inc, out


def draw(inc, out, rng, level_quota, out_random, out_borderline, exclude=(), extras=True, log=None):
    log = log if log is not None else []
    exclude = set(exclude)
    inc_av = inc[~inc.index.isin(exclude)]
    out_av = out[~out.index.isin(exclude)]

    parts = []
    for level, q in level_quota.items():
        stratum = inc_av[inc_av.final_level == level]
        got = spread_pick(stratum, min(q, len(stratum)), rng)
        if len(got) < q:
            log.append(f"level {level}: only {len(got)} papers available, quota {q} "
                       f"(Section 8: 'or all, if fewer')")
        parts.append(got)
    included = pd.concat(parts)

    if extras:
        included, n_j = repair_quota(included, inc_av, MIN_JOURNAL, "q_journal", rng,
                                     "stratum", log, "[ML] journal papers")
        included, n_r = repair_quota(included, inc_av, MIN_NEW_RULES, "q_new_rules", rng,
                                     "stratum", log, "[ML] R27-R32 or synthetic span")
        log.append(f"[ML] journal papers in the included set: {n_j} (need {MIN_JOURNAL})")
        log.append(f"[ML] R27-R32-or-synthetic papers: {n_r} (need {MIN_NEW_RULES})")

    rand = spread_pick(out_av, out_random, rng)
    rand = rand.assign(stratum="out:random")
    rest = out_av[out_av.borderline & ~out_av.index.isin(rand.index)]
    bord = spread_pick(rest, out_borderline, rng).assign(stratum="out:borderline")
    if len(bord) < out_borderline:
        log.append(f"borderline OUT: only {len(bord)} of {out_borderline} available "
                   f"({int(out_av.borderline.sum())} medium/low in the frame)")
    outs = pd.concat([rand, bord])

    if extras:
        for half, name in [("out:random", "random"), ("out:borderline", "borderline")]:
            if int(outs.q_rl_theory.sum()) >= MIN_RL_THEORY:
                break
            frame = out_av[out_av.borderline] if half == "out:borderline" else out_av
            frame = frame.assign(stratum=half)
            sub = outs[outs.stratum == half]
            fixed, _ = repair_quota(sub, frame[~frame.index.isin(outs.index) | frame.index.isin(sub.index)],
                                    MIN_RL_THEORY - int(outs[outs.stratum != half].q_rl_theory.sum()),
                                    "q_rl_theory", rng, "stratum", log, f"[ML] RL/theory ({name} half)")
            outs = pd.concat([outs[outs.stratum != half], fixed])
        log.append(f"[ML] RL-or-theory papers in the OUT set: {int(outs.q_rl_theory.sum())} "
                   f"(need {MIN_RL_THEORY})")
    return included, outs


# ---------------------------------------------------------------------------- codebook for the panel
def codebook_html():
    """Sections 4 and 6 of INSTRUCTIONS_ML.md, word for word (Section 6: 'The same definitions go to
    Claude and to the human annotators, word for word'), as HTML."""
    src = (ROOT / "INSTRUCTIONS_ML.md").read_text(encoding="utf-8").splitlines()
    starts = [i for i, l in enumerate(src) if l.startswith("## 4.")]
    ends = [i for i, l in enumerate(src) if l.startswith("## 5.")]
    s4 = src[starts[0]:ends[0]]
    starts6 = [i for i, l in enumerate(src) if l.startswith("## 6.")]
    ends6 = [i for i, l in enumerate(src) if l.startswith("## 7.")]
    s6 = src[starts6[0]:ends6[0]]
    return md_to_html(s4 + [""] + s6)


def md_to_html(lines):
    def inline(t):
        t = html.escape(t)
        t = re.sub(r"\\\[(ML|NLP)\\\]", r"[\1]", t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", t)
        t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
        return t

    html_out, i = [], 0
    while i < len(lines):
        line = lines[i]
        if re.match(r"^\|", line) and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|?$", lines[i + 1]):
            head = [c.strip() for c in line.strip().strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            html_out.append("<table><thead><tr>"
                            + "".join(f"<th>{inline(c)}</th>" for c in head)
                            + "</tr></thead><tbody>"
                            + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>"
                                      for r in rows)
                            + "</tbody></table>")
            continue
        m = re.match(r"^(#{2,4})\s+(.*)", line)
        if m:
            lvl = min(len(m.group(1)) + 1, 5)
            html_out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>")
        elif re.match(r"^\s*[-*]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                items.append(f"<li>{inline(re.sub(r'^\s*[-*]\s+', '', lines[i]))}</li>")
                i += 1
            html_out.append("<ul>" + "".join(items) + "</ul>")
            continue
        elif line.strip():
            html_out.append(f"<p>{inline(line.strip())}</p>")
        i += 1
    return "\n".join(html_out)


# ---------------------------------------------------------------------------- panel
def panel_html(annotator, papers, codebook, family, seed, kind):
    payload = []
    for p in papers:
        row = {k: p[k] for k in PANEL_FIELDS}
        payload.append(row)
    leaked = {k for row in payload for k in row} - set(PANEL_FIELDS)
    if leaked:
        raise SystemExit(f"panel payload would leak {sorted(leaked)} - refusing to write")
    data = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    tpl = (ROOT / "scripts" / "templates" / "panel.html").read_text(encoding="utf-8")
    return (tpl.replace("__DATA__", data)
               .replace("__CODEBOOK__", codebook)
               .replace("__ANNOTATOR__", html.escape(annotator))
               .replace("__KIND__", html.escape(kind))
               .replace("__FAMILY__", html.escape(family.upper()))
               .replace("__SEED__", str(seed))
               .replace("__N__", str(len(payload))))


# ---------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", choices=["ml", "nlp"], default="ml")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--annotators", type=int, default=5)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    outdir = pathlib.Path(a.out) if a.out else OUT
    outdir.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(a.seed)
    papers, screen, codes, inc, out = build_frames(a.family)
    log = []
    extras = a.family == "ml"          # the quotas above are marked [ML] in Section 8
    included, outs = draw(inc, out, rng, LEVEL_QUOTA, OUT_RANDOM, OUT_BORDERLINE,
                          extras=extras, log=log)
    sample = pd.concat([included, outs])
    if sample.index.duplicated().any():
        raise SystemExit("duplicate papers in the sample")

    calib_inc, calib_out = draw(inc, out, rng, CALIB_QUOTA, CALIB_OUT_RANDOM, CALIB_OUT_BORDERLINE,
                                exclude=set(sample.index), extras=False, log=log)
    calib = pd.concat([calib_inc, calib_out])
    if set(calib.index) & set(sample.index):
        raise SystemExit("calibration papers overlap the 200")

    key_cols = ["paper_id", "stratum", "venue", "year", "track", "title", "url",
                "label", "confidence", "rule", "scope_group", "final_level", "final_type",
                "final_span", "topics", "mitigation_stage", "system_type", "failure_source",
                "domain", "modality", "language", "scope_rule", "scope_rule_A", "scope_rule_B",
                "disagree_fields", "adjudicated", "q_journal", "q_new_rules", "q_rl_theory",
                "rl_or_theory_terms"]

    def key_frame(df):
        d = df.reset_index(drop=True).copy()
        for c in key_cols:
            if c not in d.columns:
                d[c] = pd.NA
        for c in ("topics", "disagree_fields"):
            d[c] = d[c].apply(lambda v: "; ".join(v) if isinstance(v, (list, np.ndarray)) else v)
        return (d[key_cols].rename(columns={"label": "screen_label", "confidence": "screen_confidence",
                                            "rule": "screen_rule"})
                .sort_values(["stratum", "venue", "year", "paper_id"]))

    key_frame(sample).to_csv(outdir / "sample_200.csv", index=False)
    key_frame(calib).to_csv(outdir / "calibration_20.csv", index=False)

    codebook = codebook_html()
    panel_rows = {r["paper_id"]: r for r in
                  pd.concat([sample, calib])[PANEL_FIELDS].to_dict("records")}

    names = [f"annotator_{i}" for i in range(1, a.annotators + 1)]
    for n, name in enumerate(names, start=1):
        order_rng = np.random.default_rng(a.seed + n)       # a different random order per person
        ids = list(sample.paper_id)
        ids = [ids[i] for i in order_rng.permutation(len(ids))]
        rows = [panel_rows[i] for i in ids]
        (outdir / f"panel_{name}.html").write_text(
            panel_html(name, rows, codebook, a.family, a.seed, "the 200"), encoding="utf-8")
        pd.DataFrame({"position": range(1, len(ids) + 1), "paper_id": ids}).to_csv(
            outdir / f"order_{name}.csv", index=False)

    cal_ids = list(calib.paper_id)
    cal_ids = [cal_ids[i] for i in np.random.default_rng(a.seed).permutation(len(cal_ids))]
    (outdir / "panel_calibration.html").write_text(
        panel_html("calibration (all five annotators)", [panel_rows[i] for i in cal_ids],
                   codebook, a.family, a.seed, "the 20 calibration papers"), encoding="utf-8")
    pd.DataFrame({"position": range(1, len(cal_ids) + 1), "paper_id": cal_ids}).to_csv(
        outdir / "order_calibration.csv", index=False)

    # ------------------------------------------------------------------ summary
    def tally(df):
        t = df.groupby("stratum").size().rename("papers").reset_index()
        return t.to_string(index=False)

    inputs = []
    for f in [FAMILY[a.family][0], FAMILY[a.family][1], FAMILY[a.family][2]]:
        p = ROOT / f
        inputs.append(f"- `{f}` sha256 `{hashlib.sha256(p.read_bytes()).hexdigest()[:12]}`")
    venues = (sample.groupby(["stratum", "venue"]).size().unstack(fill_value=0))
    years = (sample.groupby(["stratum", "year"]).size().unstack(fill_value=0))
    summary = f"""# Human agreement sample ({a.family.upper()} venues), Section 8

Drawn by `scripts/sample_agreement.py`, seed **{a.seed}**, {len(sample)} papers plus
{len(calib)} calibration papers. Random inside every stratum; the strata and the quotas are
Section 8's, not a choice made here. Re-running with the same seed and the same input tables
reproduces the draw exactly.

Input tables:
{chr(10).join(inputs)}

## The 200

```
{tally(sample)}
```

By venue:

```
{venues.to_string()}
```

By year:

```
{years.to_string()}
```

## The 20 calibration papers

```
{tally(calib)}
```

## Quota checks and notes

{chr(10).join('- ' + l for l in log)}

## What the annotators get

- `panel_annotator_1..{a.annotators}.html` - one blind panel each, the same 200 papers in a
  different random order (seed {a.seed} + the annotator's number), and `order_<annotator>.csv`
  recording that order.
- `panel_calibration.html` - the 20 calibration papers, all five annotators, same order.
- Each panel shows **title, abstract, venue, year and track only**. It carries none of Claude's
  codes: the payload is restricted to {PANEL_FIELDS} and the writer refuses to run if anything else
  reaches it (Section 8.1, blind and independent).
- **Deviation from Section 8.2:** annotators see title and abstract, not the introduction and setup
  excerpts, because no PDF sections were ever fetched - so they see exactly what Claude saw
  (`abstract_only = true`), which is what the comparison needs, but both are thinner than Section 8
  intends. Recorded in decisions.md.
- Answers stay in the annotator's own browser (localStorage) until they press Export, which writes
  `agreement_<annotator>.csv` and `.json`. Nothing is sent anywhere.

## Not in this script

`sample_200.csv` and `calibration_20.csv` hold Claude's codes. They are the key for scoring, **not
for the annotators**. Agreement itself (Fleiss' kappa, Krippendorff's alpha, Cohen's kappa against
the human majority, leave-one-out, bootstrap intervals) is Section 8's "What to compute" and is not
built yet; it needs the five returned files.
"""
    (outdir / "sample_summary.md").write_text(summary, encoding="utf-8")

    print(f"wrote {outdir}/")
    print(tally(sample))
    print("\n".join("  " + l for l in log))
    print(f"calibration: {len(calib)} papers")


if __name__ == "__main__":
    main()

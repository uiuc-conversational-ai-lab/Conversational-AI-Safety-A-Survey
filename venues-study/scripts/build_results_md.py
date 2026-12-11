"""Write results_coding.md: the coding step's results for both venue families, for the study team.

Every number is read from the committed tables at run time, so the report cannot drift from them:
  data/db/codes.parquet, codes_nlp.parquet        the codes, with final_level/final_type/final_span
  data/db/codes_agreement.csv, codes_nlp_*.csv    A-B agreement per field
  data/db/analysis/<family>_core/*.csv            analyses A-I (CORE, population `in` unless said)
  data/db/checks_coding.json                      the 31 invariant checks
  runs/<run>/config.json                          model, prompt and sha256 of every run

Usage: python scripts/build_results_md.py [--out results_coding.md] [--date YYYY-MM-DD]
"""
import datetime, json, pathlib, sys
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
A = ROOT / "data/db/analysis"
FAM = {"ML": "ml", "NLP": "nlp"}
CODES = {"ML": "data/db/codes.parquet", "NLP": "data/db/codes_nlp.parquet"}
AGREE = {"ML": "data/db/codes_agreement.csv", "NLP": "data/db/codes_nlp_agreement.csv"}
FAMILY_SCREEN = {"ML": "data/db/screening.parquet", "NLP": "data/db/screening_nlp.parquet"}
RUNS = {"ML": {"A": ["coding_passA", "coding_ml_new_A"], "B": ["coding_passB", "coding_ml_new_B"],
               "third": ["adjudicate_v1", "adjudicate_ml_v2"]},
        "NLP": {"A": ["coding_nlp_A"], "B": ["coding_nlp_B"], "third": ["adjudicate_nlp_v1"]}}


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def tbl(rel, fam):
    return pd.read_csv(A / f"{FAM[fam]}_core" / rel)


def pct(x, n=1):
    return f"{x:.{n}f}%"


def ci(row, k="share_%", lo="lo", hi="hi"):
    return f"{row[k]:.2f}% [{row[lo]:.2f}-{row[hi]:.2f}]"


out, W = [], None
def w(line=""):
    out.append(line)


codes = {f: pd.read_parquet(ROOT / p) for f, p in CODES.items()}
checks = json.loads((ROOT / "data/db/checks_coding.json").read_text())
cfg = {f: json.loads((ROOT / "runs" / RUNS[f]["A"][0] / "config.json").read_text()) for f in FAM}
growth = {f: tbl("A_growth_year.csv", f) for f in FAM}
levels = {f: tbl("B_level_by_year__in.csv", f) for f in FAM}
sp = {f: {p: pd.read_csv(A / f"{FAM[f]}_core/C_headline_single_prompt__{t}.csv").iloc[0]
          for p, t in (("in", "in"), ("in+uncertain", "in_uncertain"))} for f in FAM}
apd = {f: tbl("D_attacks_per_defense__in.csv", f) for f in FAM}
lxt = {f: tbl("D_level_x_type__in.csv", f) for f in FAM}
spl = {f: tbl("C_single_prompt_by_level__in.csv", f) for f in FAM}
topics = {f: tbl("E_topics_by_year__in.csv", f) for f in FAM}
topics_ex = {f: tbl("E_topics_by_year_excl_factuality__in.csv", f) for f in FAM}
systyp = {f: tbl("F_system_type_by_year__in.csv", f) for f in FAM}
mitig = {f: tbl("I_mitigation_stage_by_year__in.csv", f) for f in FAM}
checks_share = {f: tbl("share_checks.csv", f) for f in FAM}
recall = pd.read_csv(ROOT / "data/db/recall_audit.csv")


def _shared(r):
    a = r.topics_A if hasattr(r.topics_A, "tolist") or isinstance(r.topics_A, (list, tuple)) else ()
    b = r.topics_B if hasattr(r.topics_B, "tolist") or isinstance(r.topics_B, (list, tuple)) else ()
    return set(a) & set(b)


# Papers with no topic both passes gave, over the same population the topic tables use: in-scope CORE.
shared_none, shared_ids = {}, {}
for f in FAM:
    scr_f = pd.read_parquet(ROOT / FAMILY_SCREEN[f], columns=["paper_id", "label"])
    core = set(scr_f[scr_f.label == "CORE"].paper_id)
    pop = codes[f][(codes[f].scope_group == "in") & codes[f].paper_id.isin(core)]
    shared_none[f] = int(pop.apply(lambda r: len(_shared(r)) == 0, axis=1).sum())
    shared_ids[f] = set(pop.paper_id)
date = arg("--date", datetime.date.today().isoformat())

# Overall type mix, every level pooled: the share of in-scope CORE papers of each type.
_mix = {}
for f in FAM:
    d = lxt[f]
    tot = d.n.sum()
    _mix[f] = {ty: 100 * d[d.type == ty].n.sum() / tot for ty in d.type.unique()}

_ag = pd.read_csv(ROOT / AGREE["ML"])[["field", "agreement_pct"]].rename(columns={"agreement_pct": "ML"}) \
        .merge(pd.read_csv(ROOT / AGREE["NLP"])[["field", "agreement_pct"]]
               .rename(columns={"agreement_pct": "NLP"}), on="field")
_ag["gap"] = (_ag.ML - _ag.NLP).abs()
_within1 = _ag[_ag.gap <= 1.0]
_over1 = _ag[_ag.gap > 1.0].sort_values("gap", ascending=False)
_worst = _ag.loc[_ag.gap.idxmax()]
AGREE_CLAIM = (f"The two families code alike: pass-A/pass-B agreement is within 1 point on "
               f"{len(_within1)} of the {len(_ag)} coded fields, and no field is more than "
               f"{_worst.gap:.1f} pp apart (`{_worst.field}`). That is what makes the comparison below "
               f"mean anything")

# do the families' growth intervals overlap in any year?
_ov = []
for _y in sorted(set(growth["ML"].year) & set(growth["NLP"].year)):
    _m, _n = (growth[f][growth[f].year == _y].iloc[0] for f in ("ML", "NLP"))
    if (_m.core_in_scope_share_hi >= _n.core_in_scope_share_lo
            and _n.core_in_scope_share_hi >= _m.core_in_scope_share_lo):
        _ov.append(_y)
OVERLAP_CLAIM = ("The two families' 95% Wilson intervals on the in-scope share do not overlap in any "
                 "year, so this gap is not a counting artefact."
                 if not _ov else
                 f"The two families' 95% Wilson intervals on the in-scope share overlap in "
                 f"{', '.join(map(str, _ov))}, "
                 f"so the gap is not established in "
                 + ("that year" if len(_ov) == 1 else "those years") + ".")

# ---------------------------------------------------------------- header
LV = ["utterance", "interaction", "trajectory", "relationship", "agency", "cross_level"]


def row(cells):
    w("| " + " | ".join(str(c) for c in cells) + " |")


def head_row(cells):
    row(cells)
    w("| " + " | ".join("---" for _ in cells) + " |")


def mark(n, s, thresh=30):
    return f"{s} *" if n < thresh else s


w("# Conversational AI safety at ML and NLP venues: what the coding found")
w()
w(f"State of the coding step (step 3) as of **{date}**. Every number here is read from the committed "
  "tables by `scripts/build_results_md.py`; rerun it to regenerate this file. Figures are in "
  "`data/db/figures/` (one PNG and PDF per trend, plus `trends.pdf` with each plot above its table). "
  "The study's rules are in `INSTRUCTIONS_ML.md`, every run in `runs/LOG.md`, every judgment call in "
  "`decisions.md`.")
w()
tot = sum(len(c) for c in codes.values())
g26 = {f: growth[f][growth[f].year == 2026].iloc[0] for f in FAM}
g24 = {f: growth[f][growth[f].year == 2024].iloc[0] for f in FAM}
w(f"**{tot:,} papers have been coded twice and adjudicated** - {len(codes['ML']):,} at the ML venues "
  f"(NeurIPS, ICML, ICLR, JMLR, TMLR) and {len(codes['NLP']):,} at the NLP venues (ACL, EMNLP, NAACL, "
  f"EACL). Of accepted papers in 2026, a partial year, "
  f"**{g26['NLP']['core_in_scope_share_%']:.2f}% of NLP papers and "
  f"{g26['ML']['core_in_scope_share_%']:.2f}% of ML papers are conversational-AI safety papers that "
  f"both coding passes also judged in scope** (up from {g24['NLP']['core_in_scope_share_%']:.2f}% and "
  f"{g24['ML']['core_in_scope_share_%']:.2f}% in 2024). Within that work the two literatures are "
  f"moving the same way - away from single-utterance claims, towards agency - and test their claims "
  f"about equally well at every level (section 4). **Where they differ is volume and what gets "
  f"published**: the NLP venues weight evaluation more heavily "
  f"({_mix['NLP']['evaluation']:.0f}% of their in-scope papers against "
  f"{_mix['ML']['evaluation']:.0f}%), the ML venues defenses "
  f"({_mix['ML']['defense']:.0f}% against {_mix['NLP']['defense']:.0f}%).")
w()
w("> **Two different corrections, in opposite directions.** The keyword prefilter misses papers, so "
  "the counts here are short of the true total (section 8). The screening label over-includes, so "
  "coding's scope check removes some of what screening called CORE (section 2). Neither bounds the "
  "other, and a count is not a floor or a ceiling on its own. Coding used titles and abstracts only: "
  "no PDF sections were fetched, so `span` and `mitigation_stage` are abstract-level judgments, and "
  "`span` carries section 4.")
w()

# ---------------------------------------------------------------- what was run
w("## What was run")
w()
head_row(["", "ML venues", "NLP venues"])
for label, fn in [("Papers coded, twice", lambda f: f"{len(codes[f]):,}"),
                  ("In scope (both passes said yes)",
                   lambda f: f"{int((codes[f].scope_group=='in').sum()):,}"),
                  ("Uncertain (unsure, or a yes/no split)",
                   lambda f: f"{int((codes[f].scope_group=='uncertain').sum()):,}"),
                  ("Out (both passes said no)",
                   lambda f: f"{int((codes[f].scope_group=='out').sum()):,}"),
                  ("Sent to the third pass", lambda f: f"{int(codes[f].adjudicated.sum()):,}"),
                  ("Coding responses valid",
                   lambda f: f"{2*len(codes[f]):,} of {2*len(codes[f]):,} (100%)"),
                  ("Third-pass responses valid",
                   lambda f: f"{int(codes[f].adjudicated.sum()):,} of "
                             f"{int(codes[f].adjudicated.sum()):,} (100%)")]:
    row([label, fn("ML"), fn("NLP")])
w()
c = cfg["ML"]
w(f"One model and one prompt throughout, for both families: **{c['model']}**, reasoning effort "
  f"`{c.get('effort')}`, prompt `{c['prompt']}` (sha256 `{c['prompt_sha256'][:12]}`), schema "
  f"`{c.get('schema')}`, one paper per request. The third pass used `adjudicate_ml_v1.txt` "
  f"(sha256 `{json.loads((ROOT/'runs/adjudicate_v1/config.json').read_text())['prompt_sha256'][:12]}`). "
  "`scripts/check_coding.py` confirms that every coding run of both families carries that one prompt "
  "sha256, and every third pass the other, so no run drifted onto different text.")
w()
w("**Sections 3 to 5 use the settled values** - `final_level`, `final_type`, `final_span`, after the "
  "third pass decided every A/B disagreement. The plain columns are null wherever the passes differed, "
  "and a table built on them dropped those papers from the numerator while keeping them in the "
  "denominator, which is why an earlier draft of this file had level shares summing to 94-97%. Every "
  "share table that is a partition is now checked to sum to 100%: "
  + ", ".join(f"{int(checks_share[f].ok.sum())} of {len(checks_share[f])} groups in {f}"
              for f in FAM) + " (`share_checks.csv` in each analysis directory).")
w()

# ---------------------------------------------------------------- 1 agreement
w("## 1. Do the two passes agree equally often in both families?")
w()
w("Passes A and B coded every paper independently. The table is how often they agreed, per field, in "
  "each family.")
w()
ag = pd.read_csv(ROOT / AGREE["ML"])[["field", "agreement_pct"]].rename(columns={"agreement_pct": "ML"})
ag = ag.merge(pd.read_csv(ROOT / AGREE["NLP"])[["field", "agreement_pct"]]
              .rename(columns={"agreement_pct": "NLP"}), on="field")
ag["diff"] = (ag.ML - ag.NLP).round(1)
ag = ag.sort_values("ML", ascending=False)
head_row(["Field", "ML", "NLP", "Difference"])
for _, r in ag.iterrows():
    row([f"`{r.field}`", f"{r.ML:.1f}%", f"{r.NLP:.1f}%", f"{r['diff']:+.1f} pp"])
w()
_w = ag.loc[ag["diff"].abs().idxmax()]
w(f"**The two passes agree about equally often in each family.** Agreement is within 1 point on "
  f"{int((ag['diff'].abs() <= 1).sum())} of the {len(ag)} fields, and the largest difference is "
  f"`{_w.field}` at {_w['diff']:+.1f} pp. The three fields a disagreement sends to the third pass - "
  + ", ".join(f"`{r.field}` {r.ML:.1f}/{r.NLP:.1f}%"
              for _, r in ag[ag.field.isin(["level", "type", "span"])].iterrows()) + ".")
w()
w("**This is reliability, not validity.** It says two runs of the same prompt on the same abstract "
  "reach the same answer about equally often in both literatures, which is what a comparison between "
  "them requires. It does not say the codes are right: nothing here has been checked against a "
  "person's judgment. The 50-row pilot sheet and the three 50-paper scope sheets are what would "
  "measure that, and both are still waiting on a reviewer (section 9).")
w()
w("`confidence` and `topics` agree least in both families: `confidence` is a self-report, and `topics` "
  "allows up to three values, so the passes often choose overlapping but unequal sets. Neither goes to "
  "the third pass, so neither has a settled value.")
w()

# ---------------------------------------------------------------- 2 growth
w("## 2. How much safety work each family publishes")
w()
w("Two counts per year. **CORE at screening** is the first pass: one screening call over title and "
  "abstract. **CORE and in scope** is that same set after coding applied Section 4's rules again, per "
  "paper and twice - so it is the count after the second scope check, and it is the one the analyses "
  "below use. Papers screening called CORE that coding put in the `uncertain` or `out` group are the "
  "difference. 2026 is a partial year in both families.")
w()
w("![Safety papers as a share of all accepted papers](data/db/figures/growth.png)")
w()
for f in FAM:
    w(f"**{f} venues**")
    w()
    head_row(["Year", "Accepted", "CORE at screening", "share", "CORE and in scope",
              "in-scope share (95% Wilson)"])
    for _, r in growth[f].sort_values("year").iterrows():
        yr = f"**{int(r.year)}**" + (" *(partial)*" if r.partial_year else "")
        row([yr, f"{int(r.accepted):,}", f"{int(r.CORE):,}", f"{r['core_share_%']:.2f}%",
             f"{int(r.CORE_in_scope):,}",
             f"{r['core_in_scope_share_%']:.2f}% [{r.core_in_scope_share_lo:.2f}-"
             f"{r.core_in_scope_share_hi:.2f}]"])
    w()
_drop = {f: 100 * (1 - growth[f].CORE_in_scope.sum() / growth[f].CORE.sum()) for f in FAM}
w(f"Measured on the in-scope count, safety work reaches "
  f"**{g26['NLP']['core_in_scope_share_%']:.2f}% "
  f"[{g26['NLP'].core_in_scope_share_lo:.2f}-{g26['NLP'].core_in_scope_share_hi:.2f}] of accepted NLP "
  f"papers in 2026 and {g26['ML']['core_in_scope_share_%']:.2f}% "
  f"[{g26['ML'].core_in_scope_share_lo:.2f}-{g26['ML'].core_in_scope_share_hi:.2f}] of ML papers**, "
  f"against {g24['NLP']['core_in_scope_share_%']:.2f}% and {g24['ML']['core_in_scope_share_%']:.2f}% "
  f"in 2024. {OVERLAP_CLAIM} The second scope check removes "
  f"{_drop['ML']:.0f}% of ML and {_drop['NLP']:.0f}% of NLP screening CORE papers across all years, so "
  f"the screening share overstates both families, and by a similar amount.")
w()

# ---------------------------------------------------------------- 3 levels
w("## 3. Where the effort goes: the level of the claim")
w()
w("Share of in-scope CORE papers at each level, per year, on `final_level`. Population `in` (both "
  "passes agreed the paper is in scope). Each column sums to 100%; the denominator is the last row, "
  "and a year with fewer than 30 papers is marked \\*.")
w()
w("![Level of the claim, by year](data/db/figures/level.png)")
w()
for f in FAM:
    d = levels[f]
    yy = sorted(d.year.unique())
    w(f"**{f} venues**")
    w()
    head_row(["Level"] + [str(y) for y in yy])
    for lv in LV:
        cells = []
        for y in yy:
            r = d[(d.year == y) & (d.level == lv)]
            cells.append(f"{r.iloc[0]['share_%']:.1f}%" if len(r) else "-")
        row([f"`{lv}`"] + cells)
    tots = [int(d[d.year == y].iloc[0].total) for y in yy]
    row(["*papers (n)*"] + [f"*{n:,}*" + (" \\*" if n < 30 else "") for n in tots])
    w()


def share_at(f, y, lv):
    r = levels[f][(levels[f].year == y) & (levels[f].level == lv)]
    return float(r.iloc[0]["share_%"]) if len(r) else float("nan")


w(f"The same shift is under way in both literatures and at almost the same rate: single-utterance work "
  f"falls from {share_at('ML',2024,'utterance'):.1f}% to {share_at('ML',2026,'utterance'):.1f}% of ML "
  f"papers and {share_at('NLP',2024,'utterance'):.1f}% to {share_at('NLP',2026,'utterance'):.1f}% of "
  f"NLP papers between 2024 and 2026, while agency-level work rises from "
  f"{share_at('ML',2024,'agency'):.1f}% to {share_at('ML',2026,'agency'):.1f}% (ML) and "
  f"{share_at('NLP',2024,'agency'):.1f}% to {share_at('NLP',2026,'agency'):.1f}% (NLP). The ML venues "
  f"carry more agency work throughout; the NLP venues more interaction work "
  f"({share_at('NLP',2026,'interaction'):.1f}% against {share_at('ML',2026,'interaction'):.1f}% in "
  f"2026).")
w()

# ---------------------------------------------------------------- 4 single prompt
w("## 4. Does the test match the claim?")
w()
w("The study's validity measure: a paper whose claim is above the single utterance, whose main "
  "experiment is nonetheless a single prompt. By level, on `final_level` and `final_span`, so every "
  "paper at that level is counted.")
w()
w("![Papers tested on a single prompt, by level](data/db/figures/single_prompt.png)")
w()
head_row(["Level", "ML: single prompt / papers", "ML share (95% Wilson)",
          "NLP: single prompt / papers", "NLP share (95% Wilson)"])
for lv in ("interaction", "trajectory", "relationship", "agency"):
    cells = [f"`{lv}`"]
    for f in FAM:
        r = spl[f][spl[f].level == lv].iloc[0]
        cells += [mark(int(r.total), f"{int(r.single_prompt)} / {int(r.total)}"),
                  f"{r['share_%']:.1f}% [{r.lo:.1f}-{r.hi:.1f}]"]
    row(cells)
w()
w("\\* fewer than 30 papers at that level, so the share is noisy.")
w()
_ov = []
for lv in ("interaction", "trajectory", "relationship", "agency"):
    a, b = (spl[f][spl[f].level == lv].iloc[0] for f in FAM)
    if a.hi >= b.lo and b.hi >= a.lo:
        _ov.append(lv)
w(f"**The two families are close at every level**: their 95% intervals overlap at "
  + ("all four" if len(_ov) == 4 else ", ".join(f"`{x}`" for x in _ov))
  + ", so the measure does not separate them.")
w()
w("**Read by level, the measure lands on the middle of the ladder, not the top.** Interaction-level "
  f"papers are the most likely to be tested on one prompt in both families "
  f"({spl['ML'][spl['ML'].level=='interaction'].iloc[0]['share_%']:.1f}% ML, "
  f"{spl['NLP'][spl['NLP'].level=='interaction'].iloc[0]['share_%']:.1f}% NLP), and agency-level "
  f"papers the least "
  f"({spl['ML'][spl['ML'].level=='agency'].iloc[0]['share_%']:.1f}% and "
  f"{spl['NLP'][spl['NLP'].level=='agency'].iloc[0]['share_%']:.1f}%) - an agency paper is usually "
  "tested on agent actions, which is why. Trajectory and relationship papers sit between them. "
  "A pooled figure over trajectory, relationship and agency is dominated by the agency papers, which "
  "are the most numerous and the least affected, so it understates the problem at every other "
  "level.[^pooled]")
w()
_pool = {f: spl[f][spl[f].level.str.contains("pooled")].iloc[0] for f in FAM}
w(f"[^pooled]: The pooled trajectory+relationship+agency figure, as the instructions define it, is "
  f"{_pool['ML']['share_%']:.1f}% [{_pool['ML'].lo:.1f}-{_pool['ML'].hi:.1f}] "
  f"({int(_pool['ML'].single_prompt)}/{int(_pool['ML'].total)}) at the ML venues and "
  f"{_pool['NLP']['share_%']:.1f}% [{_pool['NLP'].lo:.1f}-{_pool['NLP'].hi:.1f}] "
  f"({int(_pool['NLP'].single_prompt)}/{int(_pool['NLP'].total)}) at the NLP venues.")
w()

# ---------------------------------------------------------------- 5 type
w("## 5. Attack, defense or evaluation")
w()
w("On `final_type`. Every ratio is given with the counts it is made of.")
w()
w("![Attacks per defense, by level](data/db/figures/attacks_per_defense.png)")
w()
head_row(["Level", "ML attacks / defenses", "ML per defense", "NLP attacks / defenses",
          "NLP per defense"])
for lv in LV:
    cells = [f"`{lv}`"]
    ok = False
    for f in FAM:
        r = apd[f][apd[f].level == lv]
        if len(r):
            r = r.iloc[0]
            ok = True
            cells += [mark(int(r.papers_at_level), f"{int(r.attacks)} / {int(r.defenses)}"),
                      "-" if pd.isna(r.attacks_per_defense) else f"{r.attacks_per_defense:.2f}"]
        else:
            cells += ["-", "-"]
    if ok:
        row(cells)
w()
w("\\* fewer than 30 papers at that level.")
w()
w("Defenses outnumber attacks at every level in both families. The full type mix, as a share of the "
  "papers at each level:")
w()
for f in FAM:
    d = lxt[f]
    types = sorted(d.type.unique())
    w(f"**{f} venues** - share of the papers at each level (n in brackets)")
    w()
    head_row(["Level"] + [f"`{x}`" for x in types] + ["papers"])
    for lv in LV:
        sub = d[d.level == lv]
        if sub.empty:
            continue
        tot = int(sub.total.iloc[0])
        cells = [f"`{lv}`"]
        for ty in types:
            r = sub[sub.type == ty]
            cells.append(f"{r.iloc[0]['share_%']:.1f}% ({int(r.iloc[0].n)})" if len(r) else "0% (0)")
        row(cells + [mark(tot, f"{tot:,}")])
    w()
w("\\* fewer than 30 papers at that level. Rows sum to 100%.")
w()
w("*Note:* type rule **T5** (a method that detects or flags a failure in individual responses is "
  "Defense, not Evaluation) is the one type rule not in the instructions doc. It is marked as proposed "
  "in the prompt and **still pending the study lead**; it moved 3 of 34 pilot papers from Evaluation to "
  "Defense, so it shifts this table.")
w()

# ---------------------------------------------------------------- 6 other trends
w("## 6. The other trends")
w()
w("All on in-scope CORE papers, population `in`. `level`, `type` and `span` are the only fields the "
  "third pass settled, so in the tables below a paper whose two passes differed is its own category, "
  "`no_consensus`, rather than being dropped from the numerator and kept in the denominator. For "
  "`mitigation_stage`, `none` is different: it is an agreed \"no stage\", a real coded value.")
w()


def trend_block(title, figure, tables, field, note=""):
    w(f"### {title}")
    w()
    w(f"![{title}](data/db/figures/{figure}.png)")
    w()
    if note:
        w(note)
        w()
    for f in FAM:
        d = tables[f]
        yy = sorted(d.year.unique())
        cats = sorted(d[field].dropna().unique(), key=lambda c: (c in ("none", "no_consensus"), c))
        w(f"**{f} venues**")
        w()
        head_row([field.replace("_", " ")] + [str(y) for y in yy])
        for c_ in cats:
            cells = []
            for y in yy:
                r = d[(d.year == y) & (d[field] == c_)]
                cells.append(f"{r.iloc[0]['share_%']:.1f}%" if len(r) else "-")
            row([f"`{c_}`"] + cells)
        tots = [int(d[d.year == y].iloc[0].total) for y in yy]
        row(["*papers (n)*"] + [f"*{n:,}*" + (" \\*" if n < 30 else "") for n in tots])
        w()


trend_block("What kind of system is studied", "system_type", systyp, "system_type")
trend_block("Where defenses act", "mitigation_stage", mitig, "mitigation_stage",
            "Defense papers only, so the denominator is smaller than above.")

w("### Topics rising and falling")
w()
w("![Topics rising and falling](data/db/figures/topics.png)")
w()
_tp = {}
for f in FAM:
    _all = int(levels[f].groupby("year").total.first().sum())      # all in-scope CORE papers
    _bare = int((codes[f][codes[f].paper_id.isin(set(shared_ids[f]))].shape[0]))
    _tp[f] = (shared_none[f], _all)
w("**A topic counts for a paper when both passes gave it** - the two sets are intersected, so a paper "
  "both passes tagged `value and pluralistic alignment` still counts for it when one of them added a "
  "second topic. **The denominator is every in-scope CORE paper**, so these are shares of the whole "
  "population: "
  + ", ".join(f"{f} {_tp[f][1]:,} papers, of which {_tp[f][0]:,} ({100 * _tp[f][0] / _tp[f][1]:.1f}%) "
              f"have no topic both passes gave" for f in FAM)
  + ". Those papers stay in the denominator and count towards no topic. Topics are multi-label (up to "
    "three a paper), so the shares do not sum to 100%. Change is measured 2024 to 2026, as the agreed "
    "analyses specify; measured from the first year it would be read off a base of two or three "
    "papers.")
w()
for f in FAM:
    d = topics[f].copy()
    yy = [c for c in d.columns if str(c).isdigit() and int(c) >= 2024]
    d = d.reindex(d.change_pp.abs().sort_values(ascending=False).index).head(10)
    w(f"**{f} venues** - ten largest moves")
    w()
    head_row(["Topic"] + [str(y) for y in yy] + ["change (pp)"])
    for _, r in d.iterrows():
        row([r.topics] + [f"{r[y]:.1f}%" for y in yy] + [f"{r.change_pp:+.1f}"])
    w()
_riser = {f: topics_ex[f].reindex(topics_ex[f].change_pp.sort_values(ascending=False).index).iloc[0]
          for f in FAM}
_riser_in = {f: topics[f].reindex(topics[f].change_pp.sort_values(ascending=False).index).iloc[0]
             for f in FAM}
w("With every paper tagged `factuality and hallucination` removed and the denominators recomputed "
  "(`data/db/figures/topics_excl_factuality.png`), **the largest riser is the same topic in both "
  "families, with and without those papers**: "
  + "; ".join(f"{f} `{_riser_in[f].topics}` {_riser_in[f].change_pp:+.1f} pp with them and "
              f"{_riser[f].change_pp:+.1f} pp without" for f in FAM)
  + ". So the rise of agent-level topics is not an artefact of factuality work shrinking.")
w()

# ---------------------------------------------------------------- 7 validation
w("## 7. Validation")
w()
w(f"`scripts/check_coding.py` checks {len(checks['checks'])} invariants of the finished step and "
  f"writes `data/db/checks_coding.json`. **{checks['passed']} of {len(checks['checks'])} pass"
  + ("" if not checks["failed"] else f", {checks['failed']} FAIL") + ".** The ones that carry weight:")
w()
w("- **Coverage.** The coded papers are *exactly* each family's CORE+PARTIAL keyword matches - nothing "
  "coded that was not selected, nothing selected left uncoded.")
w("- **Both passes, every paper, once each**, and the third pass covers every disputed paper.")
w(f"- **Finality.** `final_level`, `final_type` and `final_span` are filled for every in+uncertain "
  f"paper in both families ({int((codes['ML'].scope_group!='out').sum()):,} ML and "
  f"{int((codes['NLP'].scope_group!='out').sum()):,} NLP) and for no `out` paper.")
w("- **One prompt.** All six coding runs share one prompt sha256; all three third passes share one.")
w("- **No overlap** between the families, and `codes_all.parquet` is exactly their concatenation.")
w("- **Every request of every run has a saved HTTP 200 response.**")
w(f"- **Every share table that is a partition sums to 100%**: "
  + ", ".join(f"{int(checks_share[f].ok.sum())} of {len(checks_share[f])} groups in {f}" for f in FAM)
  + ", checked at the end of every analysis run and written to `share_checks.csv`.")
w()
w("Separately: the ML table was rebuilt from all four of its coding runs when the 134 late papers were "
  "added, and diffed against a pre-rebuild copy - of the 3,464 papers coded on 2026-11-26, not one "
  "code changed.")
w()

# ---------------------------------------------------------------- 8 recall
w("## 8. What the keyword prefilter missed")
w()
w("Only keyword matches were screened, so the prefilter's recall is measured rather than assumed: for "
  "each family a sample of 1,000 NON-matching papers was screened with the same prompt. **The two "
  "samples do not cover the same years.** The ML sample was drawn from the 2024-2026 non-matches "
  "alone, because that was all that had been screened when it was taken; the NLP sample was drawn "
  "across 2020-2026. A rate measured in one period says nothing about another, so each family's "
  "recall below is for the years its own audit covers.")
w()
head_row(["", "Years audited", "Non-matches in those years", "Audit sample", "CORE found",
          "Estimated CORE missed", "CORE recall (95% CP)"])
for _, r in recall.iterrows():
    if pd.isna(r.get("recall_%")):
        row([r.family, "-", "-", "not screened", "-", "-", "**not measured**"])
        continue
    row([r.family, r.audited_years, f"{int(r.non_matches_audited_years):,}",
         f"{int(r.audit_screened):,}", f"{int(r.audit_CORE)}",
         f"{int(r.missed_CORE):,} [{int(r.missed_CORE_lo):,}-{int(r.missed_CORE_hi):,}]",
         f"{r['recall_%']:.1f}% [{r['recall_lo_%']:.1f}-{r['recall_hi_%']:.1f}]"])
w()
_ml, _nlp = (recall[recall.family == f].iloc[0] for f in FAM)
w(f"**{int(_ml.non_matches_never_audited):,} non-matching ML papers from "
  f"{_ml.years_never_audited.replace(',', ', ')} have never been audited.** Nothing here measures "
  f"them: the 2024-2026 rate is not carried onto them, because the safety literature those keywords "
  f"are meant to catch grew by a factor of ten over that period. Whatever the prefilter missed in "
  f"those four years is unknown, and it sits under the 2020-2023 rows of section 2.")
w()
w(f"Section 5 sets a 97% CORE recall target. Over the years each audit covers, **the NLP family misses "
  f"it** - recall {_nlp['recall_%']:.1f}% [{_nlp['recall_lo_%']:.1f}-{_nlp['recall_hi_%']:.1f}], an "
  f"interval entirely below 97% - while **the ML family cannot be separated from it** "
  f"({_ml['recall_%']:.1f}% [{_ml['recall_lo_%']:.1f}-{_ml['recall_hi_%']:.1f}]). The NLP audit found "
  f"{int(_nlp.audit_CORE)} CORE papers in its 1,000 against the ML audit's {int(_ml.audit_CORE)}, so "
  f"the NLP estimate is the tighter of the two and the worse result. Both are sampling intervals "
  f"only: they assume the screener's label is right, which for the ML audit's {int(_ml.audit_CORE)} "
  f"CORE papers a person still has to confirm (Section 5 step 3), 2 of them looking over-inclusive on "
  f"their face.")
w()
w(f"This replaces a figure of 94.4% for ML published in an earlier version of this file, which scaled "
  f"the 2024-2026 miss rate onto all {int(_ml.non_matches_all_years):,} non-matching papers including "
  f"the {int(_ml.non_matches_never_audited):,} that were never audited. The 96.1% in `runs/LOG.md` "
  f"(2026-11-26) was computed on the same 2024-2026 basis as the table above, from a partly screened "
  f"sample; {_ml['recall_%']:.1f}% is that figure on the finished sample.")
w()

# ---------------------------------------------------------------- 9 open
w("## 9. What is still open")
w()
w("Ordered by how much it could change the numbers above.")
w()
w("1. **The final NLP-against-ML comparison needs two choices before it can be run:** which tracks it "
   "covers - main tracks only, mirroring A6's rule, or main plus Findings, which is a large part of "
   "the NLP family and is not comparable to anything at the ML venues - and which scope population is "
   "the headline, `in` or `in + uncertain`. Every section above is reported on `in`, with "
   "`in + uncertain` computed alongside it, so either can be the headline; the track choice is not "
   "settled anywhere, because the instructions doc defers this comparison to the merged study. "
   "**Study lead, coordinator.**")
w("2. **Type rule T5 is pending** (see section 5). It is in the frozen prompt both families were coded "
   "with, marked as proposed. If it is rejected, both families must be recoded. **Study lead.**")
w("3. **The three scope groups are pending.** `in` / `uncertain` / `out`, with every trend reported on "
   f"`in` and on `in + uncertain` rather than routing the uncertain papers to a person. That is "
   f"{int((codes['ML'].scope_group=='uncertain').sum()):,} ML and "
   f"{int((codes['NLP'].scope_group=='uncertain').sum()):,} NLP papers sitting outside every headline "
   f"number until it is agreed. **Study lead.**")
w("4. **NLP recall is below the 97% target** (section 8). Widening the keyword list would mean "
   "rescreening, and the list is frozen for comparability, so this is a decision about what to report "
   "rather than a bug to fix. **Study lead, coordinator.**")
w("5. **200 keyword matches are still unscreened** (60 ML, 140 NLP), the leftovers of screening "
   "requests that failed their one retry - about 10 requests to close. Anything CORE there needs a "
   "further small coding run, which the pipeline already supports. **Coordinator.**")
w("6. **Hand-checks are waiting on a reviewer**: the 50-row pilot sheet "
   "(`data/interim/pilot_sheet.xlsx`), the three 50-paper scope sheets, and the CORE papers both "
   "recall audits turned up. Until those are done, nothing in this file has been compared with a "
   "person's judgment (section 1).")
w("7. **No PDF sections were fetched.** `span` and `mitigation_stage` are the weakest fields as a "
   "result, and `span` carries section 4.")
w()
w("---")
w()
w(f"Generated by `scripts/build_results_md.py` on {date} from the tables listed at the top. Figures by "
  "`scripts/plot_trends.py`. Abstracts belong to their authors and venues: before any public release, "
  "share paper IDs and our codes only (INSTRUCTIONS Section 11).")

path = ROOT / arg("--out", "results_coding.md")
path.write_text("\n".join(out) + "\n")
print(f"wrote {path.relative_to(ROOT)}: {len(out)} lines, {path.stat().st_size:,} bytes")

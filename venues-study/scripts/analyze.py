"""Analyses A-I agreed on 2026-11-26, from the screening and coding tables.

A  Growth: safety papers as a share of all accepted papers, per venue and year   (screening only)
B  Where the effort goes: share of papers at each level, per year                (level)
C  Level against test: level x span, and the single-prompt share at the          (level + span)
   trajectory, relationship and agency levels
D  Attack, defense or evaluation at each level, and attacks per defense          (level + type)
E  Topics rising and falling, 2024 to 2026                                       (topics)
F  The move from chat models to agents                                           (system_type)
G  Who causes the failure, over time                                             (failure_source)
H  NLP against ML venues: level, type and span                                   (level + type + span, both families)
I  Where defenses act                                                            (mitigation_stage)

Every share gets a 95% Wilson interval (Section 9). Analyses run on CORE papers, with CORE+PARTIAL as the
robustness check (Section 9). 2026 is partial and is marked in every output.

Input : data/db/papers.parquet, data/db/screening.parquet  (always)
        data/db/codes.parquet                              (B-G, I; written by the coding step)
        data/db/screening_nlp.parquet                      (H; needs the NLP venues screened)
Output: data/db/analysis/<family>_<label set>/<letter>_*.csv, one file per table, and a printed report.
An analysis whose input is missing is reported as blocked, with what would produce it. Nothing is estimated.

Each run writes to data/db/analysis/<family>_<label set>/, so the CORE headline and the CORE+PARTIAL
robustness check of each family can be read side by side instead of overwriting one another.

Usage: python scripts/analyze.py [--set core|core_partial] [--family ml|nlp]
"""
import argparse, sys, pathlib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from repro import scope  # noqa: E402  (ROOT must be on sys.path first)
from _common import wilson  # Section 9's interval, shared with analyze_nlp_study.py

# Set by main(): data/db/analysis/<family>_<label set>/. The label set has to be part of the path, because
# Section 9 asks for CORE as the headline AND CORE+PARTIAL as the robustness check; with one directory the
# second run overwrote the first and no file said which label set had produced it.
OUT = ROOT / "data/db/analysis"
# The year whose proceedings were incomplete when we collected them, from
# config/scope.toml, where it is set once for the whole study.
PARTIAL_YEAR = scope.load().partial_year
FACTUALITY = "factuality and hallucination"
# --family: the same analyses, the same methods, the other venue family's tables (README, Section 2).
FAMILY = {"ml":  ("data/db/papers.parquet", "data/db/screening.parquet", "data/db/codes.parquet"),
          "nlp": ("data/db/papers_nlp.parquet", "data/db/screening_nlp.parquet", "data/db/codes_nlp.parquet")}

# Every trend is reported twice (2026-11-26, coordinator): on the papers both coding passes called in scope, and on
# those plus the uncertain group (unsure in either pass, or a yes/no split). Each run's tables carry the tag,
# so the two populations can never be mistaken for each other.
SCOPE_SETS = [("in", ("in",)), ("in_uncertain", ("in", "uncertain"))]
SCOPE_TAG = "in"


def with_ci(df, k, n, prefix="share"):
    ci = [wilson(a, b) for a, b in zip(df[k], df[n])]
    df[f"{prefix}_%"] = [c[0] for c in ci]
    df[f"{prefix}_lo"] = [c[1] for c in ci]
    df[f"{prefix}_hi"] = [c[2] for c in ci]
    return df


def save(df, name, tagged=True):
    """Writes <name>__<scope tag>.csv for the coded analyses, so "in" and "in + uncertain" sit side by side.

    tagged=False for a table that does not depend on the scope population: analysis A comes from the
    screening table alone, so tagging it would claim a scope population it never used.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    stem, _, ext = name.rpartition(".")
    df.to_csv(OUT / (f"{stem}__{SCOPE_TAG}.{ext}" if tagged else name), index=False)
    return df


def load(family="ml"):
    papers_p, scr_p, codes_p = FAMILY[family]
    papers = pd.read_parquet(ROOT / papers_p, columns=["paper_id", "venue", "year", "track"])
    scr = pd.read_parquet(ROOT / scr_p,
                          columns=["paper_id", "venue", "year", "track", "source", "label", "screened"])
    codes = None
    p = ROOT / codes_p
    if p.exists():
        codes = pd.read_parquet(p)
    return papers, scr, codes


def analysis_A(papers, scr, codes=None):
    print("\n=== A. Growth: safety papers as a share of all accepted papers ===")
    m = scr[scr.source == "matches"]
    years = sorted(m.year.unique())
    papers = papers[papers.year.isin(years)]
    # Screening's CORE label is a first pass. Coding then applied Section 4's rules again, per paper and
    # twice, so a CORE paper can end up out of scope. Both counts are reported: the screening count, and
    # the count the second scope check kept.
    in_ids, inunc_ids = set(), set()
    if codes is not None and "scope_group" in codes.columns:
        in_ids = set(codes[codes.scope_group == "in"].paper_id)
        inunc_ids = set(codes[codes.scope_group.isin(["in", "uncertain"])].paper_id)
    rows = []
    for (v, y), g in papers.groupby(["venue", "year"]):
        sub = m[(m.venue == v) & (m.year == y)]
        lab, core = sub.label, sub[sub.label == "CORE"].paper_id
        rows.append({"venue": v, "year": y, "accepted": len(g),
                     "CORE": int((lab == "CORE").sum()),
                     "CORE_in_scope": int(core.isin(in_ids).sum()),
                     "CORE_in_uncertain": int(core.isin(inunc_ids).sum()),
                     "CORE_PARTIAL": int(lab.isin(["CORE", "PARTIAL"]).sum()),
                     "unscreened": int(lab.isna().sum()), "partial_year": y == PARTIAL_YEAR})
    df = pd.DataFrame(rows)
    for col, pre in (("CORE", "core_share"), ("CORE_in_scope", "core_in_scope_share"),
                     ("CORE_in_uncertain", "core_in_uncertain_share"),
                     ("CORE_PARTIAL", "core_partial_share")):
        df = with_ci(df, col, "accepted", pre)
    save(df, "A_growth_venue_year.csv", tagged=False)
    tot = df.groupby("year")[["accepted", "CORE", "CORE_in_scope", "CORE_in_uncertain",
                              "CORE_PARTIAL", "unscreened"]].sum().reset_index()
    for col, pre in (("CORE", "core_share"), ("CORE_in_scope", "core_in_scope_share"),
                     ("CORE_in_uncertain", "core_in_uncertain_share")):
        tot = with_ci(tot, col, "accepted", pre)
    tot["partial_year"] = tot.year == PARTIAL_YEAR
    save(tot, "A_growth_year.csv", tagged=False)
    print(tot.to_string(index=False))
    print("\nper venue (CORE share %, with 95% Wilson interval):")
    cell = df.apply(lambda r: "%s [%s-%s]" % (r["core_share_%"], r["core_share_lo"], r["core_share_hi"])
                    if r["accepted"] else "", axis=1)
    piv = df.assign(cell=cell).pivot(index="venue", columns="year", values="cell")
    print(piv.to_string())
    print("\nFloor, not a point estimate: only keyword matches were screened, "
          f"{int(df.unscreened.sum())} papers are still unscreened, and the recall audit estimates "
          "~120 missed CORE papers (runs/LOG.md, 2026-11-26).")
    return df


# Every share table that is a partition is checked: its categories must sum to its denominator, and so
# to 100%. B, C and D summed to 94-97% because `groupby` drops a null from the numerator while the
# denominator still counts the paper. Collected here, written to share_checks.csv, printed per table.
SHARE_CHECKS = []


def check_partition(df, name, group_cols=(), n_col="n", total_col="total", share_col="share_%"):
    rows = []
    groups = df.groupby(list(group_cols)) if group_cols else [("(all)", df)]
    for g, sub in groups:
        g = "|".join(map(str, g)) if isinstance(g, tuple) else str(g)
        n_sum, denom = int(sub[n_col].sum()), int(sub[total_col].iloc[0])
        share_sum = round(float(sub[share_col].sum()), 2)
        rows.append({"table": name, "group": g, "categories": len(sub), "n_sum": n_sum,
                     "denominator": denom, "share_sum_%": share_sum,
                     "ok": n_sum == denom and abs(share_sum - 100.0) <= 0.05})
    SHARE_CHECKS.extend(rows)
    bad = [r for r in rows if not r["ok"]]
    print(f"    share check {name}: " + ("PASS (every group sums to 100%)" if not bad else
          f"FAIL in {len(bad)} of {len(rows)} groups, e.g. {bad[0]['group']} "
          f"sums to {bad[0]['share_sum_%']}% ({bad[0]['n_sum']} of {bad[0]['denominator']} papers)"))
    return not bad


def final(keep, field):
    """level, type and span AFTER the third pass settled every A/B disagreement.

    The plain column is null wherever the two passes differed, so a table built on it drops those
    papers from the numerator and keeps them in the denominator. Section 7 settles exactly these three
    fields, so the analyses use the settled value.
    """
    col = f"final_{field}"
    if col not in keep.columns:
        print(f"    NOTE: no {col} column: the third pass has not been merged for this table, so "
              f"`{field}` is used and is null wherever the passes differed")
        return keep[field]
    return keep[col]


def consensus(keep, field):
    """A field with no adjudicated value, with the disagreements kept as their own category.

    Only level, type and span go to the third pass. For the rest a null means the two passes differed,
    and such a paper becomes `no_consensus` rather than vanishing from a share. mitigation_stage is the
    exception: a null there can equally mean both passes said there is no stage, which is a real coded
    value (decisions.md, 2026-11-26), and `disagree_fields` is what tells the two apart.
    """
    if "disagree_fields" in keep.columns:
        dis = keep.disagree_fields.fillna("").apply(
            lambda s: field in set(x for x in str(s).split(";") if x))
    else:
        dis = pd.Series(False, index=keep.index)
    return keep[field].astype(object).where(keep[field].notna(),
                                            dis.map({True: "no_consensus", False: "none"}))


def shares(keep, field, by, name, values=None, base=None):
    """A partition table: counts per category within each group, the denominator, the share with a 95%
    Wilson interval, and the sum-to-100% check. `by` is one column; `base` sets another denominator
    (analysis I counts defense papers only); `values` replaces the field's own column."""
    d = keep.assign(_v=values if values is not None else keep[field])
    b = d if base is None else base
    g = d.groupby([by, "_v"]).size().rename("n").reset_index().rename(columns={"_v": field})
    g["total"] = g[by].map(b.groupby(by).size())
    out = with_ci(g, "n", "total")
    save(out, name)
    check_partition(out, name.replace(".csv", ""), group_cols=(by,))
    return out


def need_codes(letter, what):
    print(f"\n=== {letter} === BLOCKED: {what}")
    print("    Produce data/db/codes.parquet first: the coding step with prompts/code_ml_v1.txt "
          "(passes A and B, one paper per request).")


def select_scope(codes, groups):
    """Keep the papers in the given scope groups. Scope is three groups, not a filter (see build_codes.py).

    in        both passes said yes
    out       both passes said no        - never analysed
    uncertain unsure in either pass, or a yes/no split
    No paper is dropped on one pass's word, and nothing here decides an uncertain paper either way: the
    caller runs the analyses once on "in" and once on "in + uncertain" and both tables are reported.
    """
    if "scope_group" not in codes.columns:
        # A single-pass table has no groups: say so rather than silently analysing everything.
        print("\ncriterion 1 (in scope): no scope_group column (single-pass codes): every paper kept")
        return codes, 0, 0
    counts = codes.scope_group.value_counts()
    keep = codes[codes.scope_group.isin(groups)].copy()
    print(f"\ncriterion 1 (in scope), population '{'+'.join(groups)}': {len(keep)} of {len(codes)} papers "
          + ", ".join(f"{g} {int(counts.get(g, 0))}" for g in ("in", "uncertain", "out")))
    return keep, int(counts.get("out", 0)), int(counts.get("uncertain", 0))


def analysis_B_to_I(codes, scr, label_set, groups=("in",)):
    codes, n_dropped, n_split = select_scope(codes, groups)
    keep = codes[codes.paper_id.isin(set(scr[scr.label.isin(label_set)].paper_id))].copy()
    keep = keep.merge(scr[["paper_id", "venue", "year"]], on="paper_id", how="left")
    # B, C and D run on the settled values; everything else keeps a disagreement as its own category.
    keep["lvl"], keep["typ"], keep["spn"] = (final(keep, "level"), final(keep, "type"),
                                            final(keep, "span"))

    print("\n=== B. Share of papers at each level, per year ===")
    b = shares(keep, "level", "year", "B_level_by_year.csv", values=keep.lvl)
    print(b.pivot(index="level", columns="year", values="share_%").fillna(0).to_string())

    print("\n=== C. Level against test (level x span) ===")
    c = shares(keep, "span", "lvl", "C_level_x_span.csv", values=keep.spn).rename(
        columns={"lvl": "level"})
    save(c, "C_level_x_span.csv")
    print(c.pivot(index="level", columns="span", values="n").fillna(0).to_string())
    # The validity measure, per level: a claim above the single utterance tested on one prompt.
    rows = []
    for lv in ("interaction", "trajectory", "relationship", "agency"):
        sub = keep[keep.lvl == lv]
        k, n = int((sub.spn == "single_prompt").sum()), len(sub)
        s, lo, hi = wilson(k, n)
        rows.append({"level": lv, "single_prompt": k, "total": n, "share_%": s, "lo": lo, "hi": hi,
                     "under_30": n < 30})
    deep = keep[keep.lvl.isin(["trajectory", "relationship", "agency"])]
    k, n = int((deep.spn == "single_prompt").sum()), len(deep)
    s, lo, hi = wilson(k, n)
    rows.append({"level": "trajectory+relationship+agency (pooled)", "single_prompt": k, "total": n,
                 "share_%": s, "lo": lo, "hi": hi, "under_30": n < 30})
    byl = pd.DataFrame(rows)
    save(byl, "C_single_prompt_by_level.csv")
    save(byl[byl.level.str.contains("pooled")].drop(columns=["level", "under_30"])
         .assign(group="trajectory+relationship+agency")[["group", "single_prompt", "total",
                                                          "share_%", "lo", "hi"]],
         "C_headline_single_prompt.csv")
    print("single prompt by level:\n" + byl.to_string(index=False))

    print("\n=== D. Attack, defense or evaluation at each level; attacks per defense ===")
    d = shares(keep, "type", "lvl", "D_level_x_type.csv", values=keep.typ).rename(
        columns={"lvl": "level"})
    save(d, "D_level_x_type.csv")
    print(d.pivot(index="level", columns="type", values="n").fillna(0).to_string())
    att = keep[keep.typ == "attack"].groupby("lvl").size()
    dfs = keep[keep.typ == "defense"].groupby("lvl").size()
    lt = keep.groupby("lvl").size()
    ratio = pd.DataFrame({"level": lt.index,
                          "attacks": [int(att.get(l, 0)) for l in lt.index],
                          "defenses": [int(dfs.get(l, 0)) for l in lt.index],
                          "papers_at_level": [int(lt[l]) for l in lt.index]})
    ratio["attacks_per_defense"] = (ratio.attacks / ratio.defenses).round(2)
    ratio["under_30"] = ratio.papers_at_level < 30
    save(ratio, "D_attacks_per_defense.csv")
    print("\nattacks per defense, by level:\n" + ratio.to_string(index=False))

    print("\n=== E. Topics rising and falling ===")
    # A topic counts for a paper when BOTH passes gave it: the intersection of the two topic sets.
    # `topics` (the consensus column) is null unless the two sets are IDENTICAL, which threw away a
    # paper both passes tagged "value and pluralistic alignment" because one of them added a second
    # topic - 23% of ML and 21% of NLP in-scope CORE papers. The denominator is every in-scope CORE
    # paper, including those with no shared topic, so these are shares of the whole population.
    # Topics are multi-label (up to three a paper), so the shares do not and must not sum to 100%.
    def shared_of(r):
        a = r.topics_A if isinstance(r.topics_A, (list, tuple)) or hasattr(r.topics_A, "tolist") else ()
        b = r.topics_B if isinstance(r.topics_B, (list, tuple)) or hasattr(r.topics_B, "tolist") else ()
        return tuple(sorted(set(a) & set(b)))

    if {"topics_A", "topics_B"} <= set(keep.columns) and len(keep):
        keep["shared_topics"] = keep.apply(shared_of, axis=1)
    else:
        print("    NOTE: no topics_A/topics_B columns; falling back to the consensus column")
        keep["shared_topics"] = keep.topics.apply(lambda ts: tuple(ts) if ts is not None else ())
    n_bare = int(keep.shared_topics.apply(len).eq(0).sum())
    print(f"  {n_bare} of {len(keep)} papers ({100 * n_bare / max(len(keep), 1):.1f}%) have no topic "
          f"that both passes gave; they stay in the denominator and count towards no topic")
    for tag, sub in (("", keep),
                     ("_excl_factuality", keep[~keep.shared_topics.apply(lambda ts: FACTUALITY in ts)])):
        # `keep` already carries a `topics` column (the consensus one); renaming onto it would make
        # two columns of that name and groupby would see a 2-D key.
        ex = sub.drop(columns=["topics"]).explode("shared_topics").dropna(subset=["shared_topics"])
        ex = ex.rename(columns={"shared_topics": "topics"})
        if tag:
            ex = ex[ex.topics != FACTUALITY]
        e = ex.groupby(["topics", "year"]).size().rename("n").reset_index()
        e["year_total"] = e.year.map(sub.groupby("year").size())
        e = with_ci(e, "n", "year_total")
        piv = e.pivot(index="topics", columns="year", values="share_%").fillna(0)
        years = sorted(sub.year.unique())
        if len(years) >= 2:
            # "Topics rising and falling, 2024 to 2026" (the analyses agreed 2026-11-26). Measured from
            # the first year, the change would be read off a base of two or three papers: ML 2021 holds
            # 2 in-scope papers, so a topic in one of them "falls" by 50 points.
            base = 2024 if 2024 in years else next(
                (y for y in years if int(sub[sub.year == y].shape[0]) >= 30), years[0])
            piv["change_pp"] = (piv[years[-1]] - piv[base]).round(2)
            piv["change_from_year"], piv["change_to_year"] = base, years[-1]
            piv = piv.sort_values("change_pp", ascending=False)
        save(piv.reset_index(), f"E_topics_by_year{tag}.csv")
        save(e, f"E_topics_long{tag}.csv")
        per = sub.shared_topics.apply(len)
        SHARE_CHECKS.append({"table": f"E_topics_by_year{tag}", "group": "(multi-label, not a partition)",
                             "categories": int(ex.topics.nunique()), "n_sum": int(per.sum()),
                             "denominator": len(sub), "share_sum_%": None,
                             "ok": bool(per.max() <= 3) if len(sub) else True})
        print(f"  topics{tag or ' (all in-scope CORE papers)'}: {len(sub)} papers in the denominator, "
              f"{per.mean():.2f} shared topics each, 0-{int(per.max()) if len(sub) else 0} per paper "
              f"- multi-label, so shares do not sum to 100%")
        if not tag:
            print(piv.to_string())

    print("\n=== F. The move from chat models to agents ===")
    f = shares(keep, "system_type", "year", "F_system_type_by_year.csv",
               values=consensus(keep, "system_type"))
    print(f.pivot(index="system_type", columns="year", values="share_%").fillna(0).to_string())

    print("\n=== G. Who causes the failure, over time ===")
    g = shares(keep, "failure_source", "year", "G_failure_source_by_year.csv",
               values=consensus(keep, "failure_source"))
    print(g.pivot(index="failure_source", columns="year", values="share_%").fillna(0).to_string())

    print("\n=== I. Where defenses act ===")
    dfn = keep[keep.typ == "defense"].copy()
    i = shares(dfn, "mitigation_stage", "year", "I_mitigation_stage_by_year.csv",
               values=consensus(dfn, "mitigation_stage"), base=dfn)
    print(i.pivot(index="mitigation_stage", columns="year", values="share_%").fillna(0).to_string())

    save(pd.DataFrame([{"scope_population": "+".join(groups), "group_out_not_analysed": n_dropped,
                        "group_uncertain": n_split, "coded_in_this_population": len(keep)}]),
         "scope_filter.csv")

    print("\n=== Extra, free from criterion 9: domain ===")
    dm = shares(keep, "domain", "year", "domain_by_year.csv", values=consensus(keep, "domain"))
    print(dm.pivot(index="domain", columns="year", values="share_%").fillna(0).to_string())


def main(label_set, family="ml"):
    global OUT
    OUT = ROOT / "data/db/analysis" / f"{family}_{'core_partial' if len(label_set) > 1 else 'core'}"
    # Clear stale tables first: a table from an earlier run (or from a test with synthetic codes) must never
    # survive into a run whose inputs no longer produce it. Only this run's own directory is cleared, so the
    # four (family x label set) runs can sit side by side.
    SHARE_CHECKS.clear()
    if OUT.exists():
        for f in OUT.glob("*.csv"):
            f.unlink()
    print(f"family {family.upper()}; tables -> {OUT.relative_to(ROOT)}/")
    papers, scr, codes = load(family)
    analysis_A(papers, scr, codes)
    if codes is None:
        for letter, what in [("B", "needs the level code"), ("C", "needs level and span"),
                             ("D", "needs level and type"), ("E", "needs topics"),
                             ("F", "needs system_type"), ("G", "needs failure_source"),
                             ("I", "needs mitigation_stage")]:
            need_codes(letter, what)
    else:
        global SCOPE_TAG
        for tag, groups in SCOPE_SETS:
            SCOPE_TAG = tag
            print(f"\n{'#'*78}\n# B-I on scope population: {'+'.join(groups)}   (tables tagged __{tag})\n{'#'*78}")
            analysis_B_to_I(codes, scr, label_set, groups)
        SCOPE_TAG = SCOPE_SETS[0][0]
    allp = ROOT / "data/db/codes_all.parquet"
    print("\n=== H. NLP against ML venues ===")
    if not allp.exists():
        print("    BLOCKED: data/db/codes_all.parquet does not exist. Code and merge both families, then run")
        print("    scripts/build_codes_all.py.")
    else:
        n = pd.read_parquet(allp, columns=["family", "scope_group"])
        counts = ", ".join(f"{f} {int((n.family == f).sum()):,}" for f in ("ML", "NLP"))
        print(f"    INPUT READY: data/db/codes_all.parquet holds both families ({counts}), every in+uncertain")
        print("    paper with a final level, type and span.")
        print("    NOT RUN: H's design is an open decision (decisions.md, 2026-11-27), not Claude's to pick.")
        print("    Two choices a person must make: (1) main tracks only, mirroring A6's rule, which would drop")
        print("    the Findings papers that are a large part of the NLP family, or all tracks; (2) which scope")
        print("    population is the headline. The instructions doc defers this comparison to the merged study.")
    if SHARE_CHECKS:
        sc = pd.DataFrame(SHARE_CHECKS)
        sc.to_csv(OUT / "share_checks.csv", index=False)
        bad = sc[~sc.ok]
        print(f"\n=== Share tables: every partition must sum to 100% ===")
        print(f"    {len(sc) - len(bad)} of {len(sc)} groups across "
              f"{sc.table.nunique()} tables are consistent -> share_checks.csv")
        if len(bad):
            print("    FAILING: " + "; ".join(f"{r.table} [{r.group}] {r['share_sum_%']}%"
                                              for _, r in bad.head(8).iterrows()))
    print(f"\nTables written to {OUT.relative_to(ROOT)}/ ; label set = {'+'.join(label_set)}; "
          f"{PARTIAL_YEAR} is a partial year.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="core", choices=["core", "core_partial"])
    ap.add_argument("--family", default="ml", choices=["ml", "nlp"])
    a = ap.parse_args()
    main(["CORE"] if a.set == "core" else ["CORE", "PARTIAL"], a.family)

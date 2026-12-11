"""PREVIEW of analyses B, C, D and the NLP half of H, from the parallel NLP study's coded data.

NOT RESULTS. Who or what produced those codes is not yet confirmed: the file carries coder2_* columns and a
`resolution` column, which look like two coders and an adjudication, but nobody has told us whether the coders
were people, a model, or both. Until the study lead confirms the provenance, these numbers are a preview of what B, C
and D will look like, and must not be reported as human agreement or as this study's results.

Input : data/raw/nlp_study/coding_study_what_safety_evaluations_measure_S1_S2.xlsx (tab "S1 Full count 2024-26")
Output: data/db/analysis_nlp_study/*.csv and a printed report.

These are THEIR codes, not ours, so the mapping is stated explicitly and the limits are printed with the
numbers: their level L1-L5 = our criterion 2 minus cross-level; their span = our criterion 4 minus
model-only and none; their `contribution` collapses our six contribution types into three. Their inclusion rule
is narrower than our CORE/PARTIAL: a paper is in only if it reports an empirical measurement, so surveys,
position papers and theory without measurement are absent by construction.

Usage: python scripts/analyze_nlp_study.py
"""
import pathlib
from _common import wilson as _wilson
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "data/raw/nlp_study/coding_study_what_safety_evaluations_measure_S1_S2.xlsx"
OUT = ROOT / "data/db/analysis_nlp_study"
LEVELS = {"L1": "utterance", "L2": "interaction", "L3": "trajectory", "L4": "relationship", "L5": "agency"}
SPANS = {"single prompt": "single_prompt", "conversation": "conversation",
         "sessions": "multiple_sessions", "actions": "agent_actions", "unclear": "unclear"}
TYPES = {"benchmark or evaluation": "evaluation", "defense or training method": "defense",
         "attack or red teaming": "attack"}


def wilson(k, n, z=1.96):
    """Section 9's interval, reported to 1 dp as this preview always has."""
    return _wilson(k, n, z, digits=1)


def table(df, group, total_by=None, name=""):
    rows = []
    totals = df.groupby(total_by).size() if total_by else {None: len(df)}
    for keys, g in df.groupby(group):
        keys = keys if isinstance(keys, tuple) else (keys,)
        n = totals[keys[0]] if total_by else len(df)
        p, lo, hi = wilson(len(g), n)
        rows.append(dict(zip(group if isinstance(group, list) else [group], keys),
                         n=len(g), of=int(n), share_pct=p, lo=lo, hi=hi))
    return pd.DataFrame(rows)


def save(df, fn):
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / fn, index=False)
    return df


def main():
    s1 = pd.read_excel(SRC, sheet_name="S1 Full count 2024-26")
    inc = s1[s1.included == "yes"].copy()
    inc["level"] = inc.level.map(LEVELS)
    inc["span"] = inc.span.map(SPANS)
    inc["type"] = inc.contribution.map(TYPES)
    assert inc.level.notna().all() and inc.type.notna().all(), "unmapped level or contribution"
    print("PREVIEW, not results: the provenance of these codes is unconfirmed (see this script's docstring).")
    print(f"{len(inc)} included evaluations, ACL/EMNLP/NAACL 2024-2026 "
          f"(of {len(s1)} screened). 2026 is a partial year.\n")

    print("=== B. Where the effort goes: share of papers at each level, per year ===")
    b = save(table(inc, ["year", "level"], "year"), "B_level_by_year.csv")
    print(b.pivot(index="level", columns="year", values="share_pct").fillna(0).to_string())
    print("\nall years:"); print(table(inc, "level").sort_values("n", ascending=False)
                                 [["level", "n", "share_pct", "lo", "hi"]].to_string(index=False))

    print("\n=== C. Level against test: the single-prompt share at each level ===")
    c = save(table(inc, ["level", "span"], "level"), "C_level_x_span.csv")
    print(c.pivot(index="level", columns="span", values="n").fillna(0).astype(int).to_string())
    rows = []
    for lv, g in inc.groupby("level"):
        p, lo, hi = wilson(int((g.span == "single_prompt").sum()), len(g))
        rows.append({"level": lv, "single_prompt": int((g.span == "single_prompt").sum()),
                     "of": len(g), "share_pct": p, "lo": lo, "hi": hi})
    deep = inc[inc.level.isin(["trajectory", "relationship", "agency"])]
    p, lo, hi = wilson(int((deep.span == "single_prompt").sum()), len(deep))
    rows.append({"level": "trajectory+relationship+agency", "single_prompt": int((deep.span == "single_prompt").sum()),
                 "of": len(deep), "share_pct": p, "lo": lo, "hi": hi})
    print("\nsingle-prompt share:")
    print(save(pd.DataFrame(rows), "C_single_prompt_by_level.csv").to_string(index=False))
    print("\nsingle-prompt share by year (all levels):")
    y = [{"year": yr, **dict(zip(("share_pct", "lo", "hi"),
         wilson(int((g.span == 'single_prompt').sum()), len(g)))), "n": len(g)} for yr, g in inc.groupby("year")]
    print(save(pd.DataFrame(y), "C_single_prompt_by_year.csv").to_string(index=False))

    print("\n=== D. Attack, defense or evaluation at each level, and attacks per defense ===")
    d = save(table(inc, ["level", "type"], "level"), "D_level_x_type.csv")
    piv = d.pivot(index="level", columns="type", values="n").fillna(0).astype(int)
    print(piv.to_string())
    piv["attacks_per_defense"] = (piv.get("attack", 0) / piv.get("defense", 1)).round(2)
    print("\nattacks per defense, by level:")
    print(save(piv.reset_index(), "D_attacks_per_defense.csv")[["level", "attack", "defense", "attacks_per_defense"]]
          .to_string(index=False))
    print("\ntype shares per year:")
    t = save(table(inc, ["year", "type"], "year"), "D_type_by_year.csv")
    print(t.pivot(index="type", columns="year", values="share_pct").fillna(0).to_string())

    print("\n=== H. NLP side of the ML-vs-NLP comparison (the ML side needs our coding run) ===")
    save(table(inc, "level").assign(family="nlp"), "H_nlp_levels.csv")
    save(table(inc, "type").assign(family="nlp"), "H_nlp_types.csv")
    save(table(inc[inc.span.notna()], "span").assign(family="nlp"), "H_nlp_spans.csv")
    print("NLP reference distributions written for level, type and span.")

    print("\nLimits, printed with the numbers:")
    print("- These are the NLP study's codes, not ours, and cover ACL/EMNLP/NAACL main+Findings 2024-2026.")
    print("- Provenance unconfirmed: do not call them human codes until the study lead says who made them.")
    print("- Their inclusion needs an empirical measurement, so surveys, position papers and theory are absent:")
    print("  our criterion-3 values survey_or_position, analysis and human_study have no counterpart here.")
    print("- Their span has no model-only or none value, so our criterion 4 is not fully comparable.")
    print("- cross-level does not exist in their scheme.")
    print(f"\nTables in {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()

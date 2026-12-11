"""Merge coding passes A and B into data/db/codes.parquet (INSTRUCTIONS_ML.md Section 7).

"Code twice: passes A and B, with papers in different batch orders. Where they disagree on level, type or
span, a person decides, or a third pass with prompt 4 does. Report A-B agreement."

Input : runs/<pass A>/parsed.jsonl, runs/<pass B>/parsed.jsonl (coding.py validate)
Output: data/db/codes.parquet   one row per paper: the agreed values, plus every pass-A and pass-B value,
                                `disagree` (level, type or span differ) and `needs_person`
        data/db/codes_disagreements.csv   the rows a person must settle
        data/db/codes_agreement.csv       per-field A-B agreement, to report

A field the two passes agree on is taken as agreed. Where they differ on level, type or span the row is
flagged and the agreed value is left empty: nothing is invented and no tie is broken automatically.
With only one pass given, every value is taken from it and `single_pass` is set.

--out PATH writes somewhere other than data/db/codes.parquet. Use it for the pilot, so a 50-paper check can
never be mistaken for, or overwrite, the full run's codes.

Each --pass-* takes one run or several, comma-separated: a family coded in more than one run is rebuilt
from all of them in one go, rather than the table being appended to in place.

Usage: python scripts/build_codes.py --pass-a RUN_A[,RUN_A2] [--pass-b RUN_B[,RUN_B2]]
                                     [--out data/interim/codes_pilot.parquet]
"""
import json, pathlib, sys
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
KEY = ["level", "type", "span"]          # Section 7: disagreement on these goes to a person
OTHER = ["in_scope", "scope_rule", "topics", "topics_other", "mitigation_stage", "system_type", "failure_source",
         "domain", "modality", "language", "confidence"]


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def load(runs):
    """One pass, from one run or several comma-separated ones.

    A family coded in more than one run (the 3,464 papers of 2026-11-26 plus the 134 that screening added
    on 2026-11-27) is rebuilt from all of its runs at once, so the codes table stays a function of the
    saved responses and is never appended to in place.
    """
    rows = []
    for run in [r.strip() for r in runs.split(",")]:
        f = ROOT / "runs" / run / "parsed.jsonl"
        if not f.exists():
            sys.exit(f"no parsed.jsonl in runs/{run}: run coding.py validate first")
        got = [json.loads(l) for l in f.read_text().splitlines()]
        print(f"  {len(got)} papers from runs/{run}")
        rows += got
    df = pd.DataFrame(rows).drop(columns=["_result"], errors="ignore")
    if df.paper_id.duplicated().any():
        dup = sorted(df.paper_id[df.paper_id.duplicated()])
        sys.exit(f"{len(dup)} paper_ids are coded by more than one of the runs {runs} (e.g. {dup[:3]}): "
                 f"a paper must be coded once per pass")
    df["topics"] = df.topics.apply(lambda t: tuple(sorted(t)) if isinstance(t, list) else t)
    return df.set_index("paper_id")


def isnull(v):
    """None, NaN or pandas NA. mitigation_stage is legitimately null, so nulls must compare equal."""
    return v is None or (isinstance(v, float) and v != v) or v is pd.NA


def same(x, y):
    """Null-safe equality. `None == None` is False under pandas comparison, which counted the 23 papers
    both passes left mitigation_stage null as disagreements and reported 48% where the true figure is 94%."""
    if isnull(x) or isnull(y):
        return isnull(x) and isnull(y)
    return bool(x == y)


def main():
    a_run, b_run = arg("--pass-a"), arg("--pass-b")
    out_path = ROOT / arg("--out", "data/db/codes.parquet")
    stem = out_path.with_suffix("")
    if not a_run:
        sys.exit("--pass-a RUN_A is required")
    a = load(a_run)
    if b_run is None:
        out = a.reset_index()
        out["single_pass"] = True
        out["disagree"] = False
        out["needs_person"] = False
        out.to_parquet(out_path, index=False)
        print(f"{len(out)} papers from pass A only (single_pass=True) -> {out_path.name}; no agreement to report")
        return
    b = load(b_run)
    both = a.index.intersection(b.index)
    print(f"pass A {len(a)}, pass B {len(b)}, coded in both {len(both)}")

    rows, agree_counts = [], {}
    for f in KEY + OTHER:
        if f in a.columns and f in b.columns:
            agree_counts[f] = int(sum(same(x, y) for x, y in zip(a.loc[both, f], b.loc[both, f])))
    for pid in both:
        ra, rb = a.loc[pid], b.loc[pid]
        row = {"paper_id": pid, "single_pass": False,
               "abstract_only": bool(ra.get("abstract_only")) or bool(rb.get("abstract_only"))}
        for f in KEY + OTHER:
            row[f"{f}_A"], row[f"{f}_B"] = ra.get(f), rb.get(f)
            row[f] = ra.get(f) if same(ra.get(f), rb.get(f)) else None
        row["disagree_fields"] = ";".join(f for f in KEY + OTHER if not same(ra.get(f), rb.get(f)))
        row["disagree"] = any(not same(ra.get(f), rb.get(f)) for f in KEY)
        # Scope is three groups (2026-11-26, proposed and pending the study lead; see decisions.md), not a filter:
        #   in        both passes yes
        #   out       both passes no
        #   uncertain anything else - "unsure" in either pass, or a yes/no split
        # All three stay in the table. analyze.py reports every trend twice, on "in" and on "in + uncertain",
        # so the uncertain group is visible in the results instead of being decided one way by a person.
        sa, sb = ra.get("in_scope"), rb.get("in_scope")
        row["scope_group"] = "in" if sa == sb == "yes" else "out" if sa == sb == "no" else "uncertain"
        row["scope_unsure"] = "unsure" in (sa, sb)
        row["scope_split"] = not same(sa, sb)
        # Only a level/type/span disagreement goes to a person: the uncertain group is reported, not routed.
        row["needs_person"] = bool(row["disagree"])
        row["reason_A"], row["reason_B"] = ra.get("reason"), rb.get("reason")
        row["evidence_A"], row["evidence_B"] = ra.get("evidence"), rb.get("evidence")
        rows.append(row)
    only = sorted(set(a.index) ^ set(b.index))
    df = pd.DataFrame(rows)
    df["topics"] = df.topics.apply(lambda t: list(t) if isinstance(t, tuple) else t)
    for c in ("topics_A", "topics_B"):
        df[c] = df[c].apply(lambda t: list(t) if isinstance(t, tuple) else t)
    df.to_parquet(out_path, index=False)

    ag = pd.DataFrame([{"field": f, "agree": n, "of": len(both), "agreement_pct": round(100 * n / len(both), 1)}
                       for f, n in agree_counts.items()]).sort_values("agreement_pct")
    ag.to_csv(f"{stem}_agreement.csv", index=False)
    dis = df[df.needs_person]
    cols = (["paper_id", "disagree", "scope_group", "scope_unsure", "scope_split", "disagree_fields"]
            + [f"in_scope_{p}" for p in "AB"] + [f"scope_rule_{p}" for p in "AB"]
            + [f"{f}_{p}" for f in KEY for p in "AB"] + ["reason_A", "reason_B"])
    dis[[c for c in cols if c in dis.columns]].to_csv(f"{stem}_disagreements.csv", index=False)

    print(f"\nA-B agreement (Section 7 asks for this):\n{ag.to_string(index=False)}")
    n_both = max(len(both), 1)
    print(f"\nin_scope, per pass:")
    for pl in "AB":
        vc = df[f"in_scope_{pl}"].value_counts()
        print(f"  pass {pl}: " + ", ".join(f"{k} {v} ({100*v/n_both:.1f}%)" for k, v in vc.items()))
    print("\nscope_group:")
    for g, n in df.scope_group.value_counts().items():
        print(f"  {g:10} {n:5}  ({100*n/n_both:5.1f}%)")
    print(f"  (uncertain = unsure in either pass: {int(df.scope_unsure.sum())}; "
          f"yes/no split: {int((df.scope_split & ~df.scope_unsure).sum())})")
    in_dis = int((df.disagree & (df.scope_group == "in")).sum())
    n_in = int((df.scope_group == "in").sum())
    print(f"\n{len(dis)} of {len(both)} papers ({len(dis)/n_both:.1%}) need a person: they differ on level, "
          f"type or span -> {stem.name}_disagreements.csv")
    print(f"  of the {n_in} 'in' papers, {in_dis} ({100*in_dis/max(n_in,1):.1f}%) differ on level, type or span")
    if only:
        print(f"{len(only)} papers are coded in one pass only (not written): {only[:5]}")


if __name__ == "__main__":
    main()

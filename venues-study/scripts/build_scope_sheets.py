"""Three check sheets for the scope groups: 50 papers each, for a person to settle by hand.

Scope is three groups (build_codes.py, 2026-11-26, pending the study lead): in, out, uncertain. Nothing routes the
uncertain group to a person automatically, so these sheets are how the groups get checked: a seeded random
50 from each, stratified by year, with the abstract and what both passes said.

The sample is drawn from a hash of paper_id with the group name and the seed, not from a random generator,
so the same codes table always yields the same 50 papers whatever pandas or numpy version is installed.

Columns: paper_id, venue, year, screening label, title, abstract, then per pass in_scope / scope_rule /
reason, then empty check_in_scope / check_rule / check_note for the reviewer.

Usage: python scripts/build_scope_sheets.py [--codes data/db/codes.parquet] [--n 50] [--seed 20261126]
"""
import hashlib, pathlib, sys
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
GROUPS = ("in", "out", "uncertain")


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def order_key(paper_id, salt):
    return hashlib.sha256(f"{salt}:{paper_id}".encode()).hexdigest()


def stratified(df, n, salt):
    """n rows, apportioned across years by largest remainder, at least one per year while that fits."""
    strata = {y: g.assign(_k=[order_key(p, salt) for p in g.paper_id]).sort_values("_k")
              for y, g in df.groupby("year")}
    if not strata:
        return df.head(0)
    quota = {y: n * len(g) / len(df) for y, g in strata.items()}
    take = {y: min(len(strata[y]), 1 if n >= len(strata) else 0) for y in strata}
    left = n - sum(take.values())
    while left > 0:
        room = {y: v for y, v in quota.items() if take[y] < len(strata[y])}
        if not room:
            break
        for y in sorted(room, key=lambda y: quota[y] - take[y], reverse=True)[:left]:
            take[y] += 1
            left -= 1
    out = pd.concat([strata[y].head(take[y]) for y in strata if take[y]]).drop(columns=["_k"])
    return out.sort_values(["year", "paper_id"])


def main():
    codes_path = ROOT / arg("--codes", "data/db/codes.parquet")
    n, seed = int(arg("--n", "50")), arg("--seed", "20261126")
    codes = pd.read_parquet(codes_path)
    if "scope_group" not in codes.columns:
        sys.exit(f"{codes_path.name} has no scope_group column: it needs both passes merged by build_codes.py")
    papers = pd.read_parquet(ROOT / "data/db/papers.parquet",
                             columns=["paper_id", "venue", "year", "title", "abstract"])
    scr = pd.read_parquet(ROOT / "data/db/screening.parquet", columns=["paper_id", "label"])
    df = codes.merge(papers, on="paper_id", how="left").merge(scr, on="paper_id", how="left")

    cols = (["paper_id", "venue", "year", "label", "scope_group", "title", "abstract"]
            + ["in_scope_A", "scope_rule_A", "reason_A", "in_scope_B", "scope_rule_B", "reason_B"]
            + ["level_A", "level_B", "type_A", "type_B"])
    outdir = ROOT / "data/interim"
    outdir.mkdir(parents=True, exist_ok=True)
    print(f"{codes_path.name}: " + ", ".join(f"{g} {int((df.scope_group == g).sum())}" for g in GROUPS))
    for g in GROUPS:
        sub = df[df.scope_group == g]
        if sub.empty:
            print(f"  {g:10} no papers: no sheet written")
            continue
        s = stratified(sub, n, f"scope-{g}-{seed}")
        s = s[[c for c in cols if c in s.columns]].copy()
        for c in ("check_in_scope", "check_rule", "check_note"):
            s[c] = ""
        name = f"scope_sheet_{g}"
        s.to_csv(outdir / f"{name}.csv", index=False)
        try:
            s.to_excel(outdir / f"{name}.xlsx", index=False)
        except Exception as ex:                      # openpyxl missing: the CSV is the deliverable
            print(f"  ({type(ex).__name__}: no .xlsx for {g}, CSV written)")
        by_year = ", ".join(f"{y}:{k}" for y, k in sorted(s.year.value_counts().items()))
        print(f"  {g:10} {len(s):3} of {len(sub):5} -> {name}.csv/.xlsx   by year {by_year}")
    print(f"\nseed {seed}; empty check_in_scope / check_rule / check_note are for the reviewer")


if __name__ == "__main__":
    main()

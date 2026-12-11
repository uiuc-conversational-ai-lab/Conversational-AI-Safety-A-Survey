"""Draw the recall-audit sample (INSTRUCTIONS_ML.md Section 5): 1,000 papers from the prefilter NON-matches,
stratified by venue in proportion to size, with at least 100 each from JMLR and TMLR; the remaining papers are
split over the conferences in proportion (largest remainder). Stratum weight = non-matches in venue / sampled.

Deterministic: seed 20261124. Output: data/db/recall_audit_sample.csv (paper_id, venue, stratum_N, stratum_n, weight)
Usage: python scripts/recall_audit_sample.py [--n 1000] [--seed 20261124] [--years 2024-2026] [--out data/db/recall_audit_sample.csv]
"""
import sys, pathlib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
MIN_N = {"JMLR": 100, "TMLR": 100}
# The NLP family has four venues of its own and no small journals, so it takes a plain proportional
# allocation by venue with no floor (2026-11-26): --papers data/db/papers_nlp.parquet.


def arg(name, default):
    return type(default)(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def main(n, seed, years, out_path):
    papers = arg("--papers", "data/db/papers.parquet")
    is_nlp = "_nlp" in papers
    p = pd.read_parquet(ROOT / papers, columns=["paper_id", "venue", "year"])
    if years:
        lo, hi = (int(y) for y in years.split("-"))
        p = p[(p.year >= lo) & (p.year <= hi)]
    kw = pd.read_parquet(ROOT / arg("--prefilter",
                                    "data/db/prefilter_nlp.parquet" if is_nlp else "data/db/prefilter.parquet"),
                         columns=["paper_id", "kw_version", "kw_match"])
    non = p.merge(kw).query("not kw_match")
    N = non.venue.value_counts().sort_index()
    alloc = {} if is_nlp else {v: MIN_N[v] for v in MIN_N if v in N}
    rest = N.drop(list(alloc))
    share = rest / rest.sum() * (n - sum(alloc.values()))
    base = share.astype(int)
    base[(share - base).sort_values(ascending=False).index[: n - sum(alloc.values()) - base.sum()]] += 1
    alloc.update(base.to_dict())
    parts = []
    for v, k in sorted(alloc.items()):
        s = non[non.venue == v].sort_values("paper_id").sample(n=k, random_state=seed)
        parts.append(s.assign(stratum_N=int(N[v]), stratum_n=k, weight=N[v] / k))
    out = pd.concat(parts)[["paper_id", "venue", "kw_version", "stratum_N", "stratum_n", "weight"]]
    out.to_csv(ROOT / out_path, index=False)
    print(out.groupby("venue")[["stratum_N", "stratum_n", "weight"]].first().to_string())


if __name__ == "__main__":
    main(arg("--n", 1000), arg("--seed", 20261124), arg("--years", ""), arg("--out", "data/db/recall_audit_sample.csv"))

"""Step 2b keyword prefilter (INSTRUCTIONS_ML.md Section 5) over a paper table.

Terms: prompts/keywords_v2.txt. Title + abstract, case-insensitive, stems matched inside words; inside a term a
space or hyphen matches any run of spaces/hyphens or nothing. kw_match = strong OR (system AND safety).
Output: data/db/prefilter.parquet (paper_id, kw_version, kw_match, kw_strong, kw_system, kw_safety = matched terms)
        data/db/prefilter_summary.csv (matches per venue, year)
Default table: data/db/papers.parquet (the ML venues). --papers/--prefix run the same terms over another
table, e.g. the NLP venues: --papers data/db/papers_nlp.parquet --prefix prefilter_nlp
Usage: python scripts/prefilter.py [keywords] [--papers PATH] [--prefix NAME]
"""
import argparse, re, sys, pathlib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load_terms(path):
    groups, cur = {}, None
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("["):
            cur = line.strip("[]")
            groups[cur] = []
        else:
            groups[cur].append(line)
    return groups


def compile_terms(terms):
    out = []
    for t in terms:
        parts = [re.escape(p) for p in re.split(r"[\s\-]+", t.lower())]
        out.append((t, re.compile(r"[\s\-]*".join(parts))))
    return out


def main(kw_path, papers="data/db/papers.parquet", prefix="prefilter"):
    kw_path = ROOT / kw_path
    version = kw_path.stem.split("_")[-1]
    groups = {g: compile_terms(ts) for g, ts in load_terms(kw_path).items()}
    df = pd.read_parquet(ROOT / papers, columns=["paper_id", "venue", "year", "track", "title", "abstract"])
    text = (df.title.fillna("") + " \n " + df.abstract.fillna("")).str.lower()
    res = {g: [";".join(t for t, rx in pats if rx.search(s)) for s in text] for g, pats in groups.items()}
    out = pd.DataFrame({"paper_id": df.paper_id, "kw_version": version,
                        "kw_strong": res["strong"], "kw_system": res["system"], "kw_safety": res["safety"]})
    out["kw_match"] = (out.kw_strong != "") | ((out.kw_system != "") & (out.kw_safety != ""))
    out = out[["paper_id", "kw_version", "kw_match", "kw_strong", "kw_system", "kw_safety"]]
    out.to_parquet(ROOT / f"data/db/{prefix}.parquet", index=False)
    summ = df[["venue", "year"]].assign(kw_match=out.kw_match.values).groupby(["venue", "year"]).kw_match.agg(
        papers="size", matches="sum").reset_index()
    summ["share"] = (summ.matches / summ.papers).round(4)
    summ.to_csv(ROOT / f"data/db/{prefix}_summary.csv", index=False)
    print(f"{version}: {int(out.kw_match.sum())} of {len(out)} papers match ({out.kw_match.mean():.1%}); "
          f"strong-only route: {int((out.kw_strong != '').sum())}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("keywords", nargs="?", default="prompts/keywords_v2.txt")
    ap.add_argument("--papers", default="data/db/papers.parquet")
    ap.add_argument("--prefix", default="prefilter")
    a = ap.parse_args()
    sys.exit(main(a.keywords, a.papers, a.prefix))

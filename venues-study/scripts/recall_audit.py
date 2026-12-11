"""Estimate how many CORE papers the keyword prefilter missed, per venue family (Section 5, step 3).

The prefilter is the only reason a paper is never screened, so its recall has to be measured rather than
assumed. For each family a sample of NON-matching papers was screened with the same prompt as the
matches (`source == "audit"` in the screening table). The CORE papers found there are the misses; scaled
up by the sampling fraction they estimate the misses in the whole non-matching set.

  missed CORE   = non_matches * k / n          k = audit CORE, n = audit papers screened
  CORE recall   = found / (found + missed)     found = CORE among the keyword matches

Both are computed ONLY over the years the audit sample covers, and `found` is restricted to the same
years. The ML sample was drawn from the 2024-2026 non-matches alone, because that was all that had been
screened when it was taken; its 2020-2023 non-matches have never been audited and are reported as such
rather than being given an estimate.

The interval on k/n is Clopper-Pearson (exact binomial), as reported on 2026-11-26, and is carried
through to both the missed count and the recall. It is sampling error only: it says nothing about the
screener agreeing with a person, which Section 5 step 3 still requires for the CORE papers the audit
turned up.

Output: data/db/recall_audit.csv and a printed report. Usage: python scripts/recall_audit.py
"""
import json, pathlib, sys
import pandas as pd
from scipy.stats import beta

ROOT = pathlib.Path(__file__).resolve().parents[1]
FAMILIES = {"ML":  ("data/db/prefilter.parquet", "data/db/screening.parquet",
                    "data/db/papers.parquet"),
            "NLP": ("data/db/prefilter_nlp.parquet", "data/db/screening_nlp.parquet",
                    "data/db/papers_nlp.parquet")}


def cp(k, n, conf=0.95):
    """Clopper-Pearson interval for k of n."""
    a = (1 - conf) / 2
    lo = 0.0 if k == 0 else beta.ppf(a, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a, k + 1, n - k)
    return lo, hi


rows = []
for fam, (pre_p, scr_p, pap_p) in FAMILIES.items():
    pre = pd.read_parquet(ROOT / pre_p, columns=["paper_id", "kw_match"])
    scr = pd.read_parquet(ROOT / scr_p, columns=["paper_id", "source", "label", "year"])
    years = pd.read_parquet(ROOT / pap_p, columns=["paper_id", "year"])
    nm = pre[~pre.kw_match.astype(bool)].merge(years, on="paper_id")

    audit = scr[scr.source == "audit"]
    n = int(audit.label.notna().sum())
    if n == 0:
        rows.append({"family": fam, "non_matches_all_years": len(nm), "audit_screened": 0,
                     "note": "audit sample drawn but not screened"})
        continue
    # The audit sample covers only the years it was drawn from. The ML sample was drawn from the
    # 2024-2026 non-matches alone (that was all that had been screened when it was taken), so its rate
    # may not be scaled onto the 2020-2023 non-matches: those were never audited, and the recall below
    # is for the audited years only.
    ay = sorted(int(y) for y in audit.year.dropna().unique())
    audited = f"{ay[0]}-{ay[-1]}" if len(ay) > 1 else str(ay[0])
    covered = set(ay)
    nm_in = int(nm.year.isin(covered).sum())
    nm_out = int(len(nm) - nm_in)
    out_years = sorted({int(y) for y in nm.year.unique()} - covered)
    k = int((audit.label == "CORE").sum())
    k_cp = int(audit.label.isin(["CORE", "PARTIAL"]).sum())
    m = scr[(scr.source == "matches") & (scr.label == "CORE")]
    found = int(m.year.isin(covered).sum())
    lo, hi = cp(k, n)
    missed, m_lo, m_hi = nm_in * k / n, nm_in * lo, nm_in * hi
    rows.append({
        "family": fam, "audited_years": audited, "non_matches_audited_years": nm_in,
        "non_matches_never_audited": nm_out,
        "years_never_audited": ",".join(map(str, out_years)) if out_years else "",
        "non_matches_all_years": len(nm), "audit_screened": n, "audit_CORE": k,
        "audit_CORE_PARTIAL": k_cp, "audit_rate_%": round(100 * k / n, 2),
        "audit_rate_lo_%": round(100 * lo, 2), "audit_rate_hi_%": round(100 * hi, 2),
        "missed_CORE": round(missed), "missed_CORE_lo": round(m_lo), "missed_CORE_hi": round(m_hi),
        "CORE_found_in_matches": found,
        "recall_%": round(100 * found / (found + missed), 1),
        # a bigger miss count means lower recall, so the interval flips
        "recall_lo_%": round(100 * found / (found + m_hi), 1),
        "recall_hi_%": round(100 * found / (found + m_lo), 1),
        "note": f"{audited} only; sampling error only" if nm_out else "all years; sampling error only"})

df = pd.DataFrame(rows)
df.to_csv(ROOT / "data/db/recall_audit.csv", index=False)
pd.set_option("display.width", 200)
print(df.to_string(index=False))
print("\nSection 5 sets a 97% CORE recall target.")
for _, r in df.iterrows():
    if r.get("recall_%") is None or pd.isna(r.get("recall_%")):
        print(f"  {r.family}: the audit sample was drawn but not screened, so recall is unmeasured.")
        continue
    verdict = "meets" if r["recall_lo_%"] >= 97 else (
        "misses" if r["recall_hi_%"] < 97 else "cannot be separated from")
    print(f"  {r.family} ({r.audited_years}): recall {r['recall_%']}% "
          f"[{r['recall_lo_%']}-{r['recall_hi_%']}], {verdict} the target; an estimated "
          f"{int(r.missed_CORE):,} [{int(r.missed_CORE_lo):,}-{int(r.missed_CORE_hi):,}] CORE papers "
          f"never reached screening in those years.")
    if r.non_matches_never_audited:
        print(f"      {int(r.non_matches_never_audited):,} non-matching papers from "
              f"{r.years_never_audited} were NEVER audited, so nothing here measures them.")
print(f"\nwrote data/db/recall_audit.csv")

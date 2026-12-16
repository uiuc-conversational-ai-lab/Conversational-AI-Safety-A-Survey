# Extending the study

The original 2020–2026 paper is a fixed snapshot. For a new venue-year, create a new branch or data snapshot (never overwrite reported counts or rerun previously coded papers merely because a new conference appears).

```bash
python -m repro extend --venue iclr --year 2027
```

This prints a plan only. No model calls or file changes occur.

1. Update the new snapshot's `config/scope.toml` to include the venue-year. Confirm proceedings are available; keep incomplete years marked as partial. For ICML/JMLR verify volume numbers; for ACL-family venues account for years when they were not held.
2. Collect new proceedings metadata and titles/abstracts using the relevant collection scripts. Use local `data/raw/`, `data/interim/`, and `data/db/` folders. Preserve identifiers and record source URLs, dates and denominators. The original collection scripts are included for reference and require their external data/services; they were not re-executed for this public release. Install optional dependencies with `python -m pip install -r requirements-collection.txt`.
3. Apply `scripts/prefilter.py` with `prompts/keywords_v2.txt`. Screen matches only; use an explicit model, the frozen screening prompt, and fresh run names. The original screening scripts require local publication tables (with title/abstract). Do not publish request or response payloads or API credentials.
4. Independently code CORE/PARTIAL records using `code_ml_v2.txt`; adjudicate disagreements using the frozen adjudication SYSTEM prompt. Use new runs for A, B and adjudication and record the actual model/version, reasoning settings and prompt digests. Paid API commands require explicit confirmation and credentials configured locally.
5. Export categorical decisions only. Respect the original inclusion rule, and merge labels exactly as in the reported analysis. Deduplicate by paper identifier, verify counts and keep new results and figures separate from the frozen paper snapshot. If a model changes, disclose the change and validate comparability; do not assume model behavior stays constant.
6. Validate new data before adding it to public tables. The included offline script verifies the original release; adding a different year requires an explicitly versioned dataset and updated tests, not changing the original expected totals.

## Completing the final follow-up batch

If the actual saved follow-up data become available, add `data/screening_additional.csv` with the 200 original unscreened matching paper IDs and their CORE/PARTIAL/OUT labels; add `data/coded_additional.csv` with the same public columns as `coded_original.csv.gz`, for the 35 coded papers. Preserve the two original inclusion decisions and final labels. Run `python -m repro verify`; it checks exact ID coverage, 24 additional inclusions and all final level/contribution/evaluation-scope tables. Update the documentation only after verification. Record the additional execution configurations as well. Do not synthesize individual records from aggregate differences.

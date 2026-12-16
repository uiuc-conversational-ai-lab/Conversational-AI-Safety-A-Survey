# Literature analysis pipeline

## Scope and inclusion

We collected publication records from ACL, EMNLP, NAACL, EACL, NeurIPS, ICML, ICLR, JMLR and TMLR, 2020–2026, with the records available on 24–26 November 2026. The ML and NLP records were processed separately using the same rules. Sources include ACL Anthology, PMLR, conference listings, JMLR, OpenReview and OpenAlex. The venue and track rules are in `../config/scope.toml`.

1. Apply the frozen keyword list to titles and abstracts: strong safety term OR (system term AND safety term).
2. Screen keyword matches as CORE (main contribution), PARTIAL (secondary contribution) or OUT. A non-match audit was separate from the main analysis.
3. Independently code CORE and PARTIAL records twice. Resolve disagreements on primary level, contribution type and evaluation scope with a third pass; do not use that pass to override inclusion. Include only CORE papers for which both original coding passes say yes to in-scope.
4. Merge the original interaction and trajectory labels into dialogue for reporting; rename relationship to multi-session. Cross-level is a coding category for broad papers, not a separate safety level.
5. Compare the final labels with independent human annotation on the stratified 100-paper sample (see [annotation](../annotation/README.md)).

The archived initial run configurations record `gpt-5.6-luna`, medium reasoning effort, up to 20 titles/abstracts per screening request and one per coding request. The archived templates contain legacy wording (including references to Claude and a drafting note concerning the detection rule). They are preserved verbatim for provenance; wording in a template is not proof of which model executed a run. The follow-up run configurations are not in the supplied archive and should be checked against the authors' records. The exact adjudication SYSTEM text reconstructed from the original generator matches the archived run hash; `adjudicate_ml_v1_system.txt` contains that text, whereas `adjudicate_ml_v1.txt` is the human-readable full template with SYSTEM/USER markers.

## Reported and released coverage

| Stage | Original | Additional | Reported final |
|---|---:|---:|---:|
| Keyword-matching records screened | 44,704 | 200 | 44,904 |
| Coded | 8,674 | 35 | 8,709 |
| Included | 5,715 | 24 | 5,739 |

The public categorical exports are based on the original saved records. The final aggregate tables come from the paper's reported tables. The individual outputs for the later 200 records have not been supplied in this archive; the final 24 included records therefore cannot be individually reconstructed here. No paper IDs or labels were imputed. `python -m repro verify` checks the original records, all final marginals and the exact aggregate differences; it does not claim to independently reproduce the late batch from source texts.

In the original non-match audit, the LLM gave CORE to 4 of 1,000 sampled ML non-matches (2024–2026) and 15 of 1,000 NLP non-matches (2020–2026). The audit was not human validated and does not establish recall across all years. Counts are restricted to the selected venues.

## Offline analysis

From `venues-study/`, run `python -m repro run`. This verifies counts and agreement, writes derived aggregate differences and confusion matrices, and regenerates data-equivalent plots into `build/`. `python -m repro provenance` prints file digests. No API keys or paid requests are needed.

For an extension requiring new model calls, see [Extending](EXTENDING.md). The public release does not contain licensed full abstracts, request payloads, operational logs or private execution environments. These are necessary to replay the exact original model calls. LLM outputs can be nondeterministic; rerunning is not identical to verifying archived decisions.

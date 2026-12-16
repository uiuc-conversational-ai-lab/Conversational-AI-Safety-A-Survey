# Data dictionary

Files in `data/` are public CSV exports of the original stored tables. Gzip is standard compression and can be read by pandas or the Python standard library.

| File | Rows | Fields |
|---|---:|---|
| `prefilter_original.csv.gz` | 108,422 | paper_id, family, kw_match |
| `screening_original.csv.gz` | 46,904 | paper_id, family, venue, year, track, kw_match, screened, label, rule, model, effort, prompt, run |
| `coded_original.csv.gz` | 8,674 | paper_id, family, venue, year, track, label, both in_scope/level/type/span decisions, scope_group, final_level/type/span, adjudicated, abstract_only |

The screening export includes 44,904 keyword matches and a separate 2,000-record non-match audit. The 200 unscreened original matches have missing labels. The final paper counts incorporate their follow-up results at aggregate level only.

- `paper_id`: source-derived identifier; the key linking files.
- `family`: ML or NLP; `venue`, `year`, `track`: publication metadata.
- `kw_match`: passed the keyword filter. `screened`: screening output available in original snapshot.
- `label`: CORE, PARTIAL or OUT. `rule`: decision-rule identifier from the frozen prompt.
- `in_scope_A/B`: independent yes, no or unsure decisions.
- `scope_group`: in if both yes; out if both no; uncertain otherwise.
- `level_A/B`, `type_A/B`, `span_A/B`: independent coding labels.
- `final_level/type/span`: agreed or adjudicated labels, potentially missing for excluded papers.
- `adjudicated`: disagreement resolved by third pass; `abstract_only`: title and abstract only.
- `model/effort/prompt/run`: screening metadata, not raw responses.

Reporting maps interaction + trajectory to dialogue, and relationship to multi_session. Cross_level is retained separately. Final contribution types: attack, defense, evaluation, analysis, human_study, survey_position. Evaluation scope: single_prompt, conversation, multiple_sessions, agent_actions, synthetic_or_model_only, none.

`paper_counts/` contains growth (denominator and included count per family/year), level trends, contribution counts, level-by-contribution and level-by-evaluation-scope matrices, and screening flow. All refer to the final reported aggregate snapshot. See [Pipeline](PIPELINE.md) for the difference from the original publication-level exports.

The archive includes exact prompts and schemas, including original terminology and drafting notes. Public categorical exports exclude free-text evidence and operational details. See [annotation](../annotation/README.md) for the independent labels and sample weights.

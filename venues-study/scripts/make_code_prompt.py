"""Write prompts/code_ml_v1.txt and schemas/code.json from INSTRUCTIONS_ML.md plus the field list the team
agreed on 2026-11-26 (decisions.md).

Everything the instructions doc already defines is copied from it word for word, as Section 7 requires:
the Prompt 3 template, and Section 6 in full (D1 Level with rules L1-L8, D2 Contribution type with T1-T4,
D3 Span, D4 Topic list, the tags). The topic enum of schemas/code.json is extracted from D4 in the same
run, so the prompt and the validator can never drift apart.

Three fields are NEW here and are not in the instructions doc (criteria 7-9 of the agreed list): system_type,
failure_source, domain. modality and language come from Section 6's Tags table and are required by it. Their definitions live in NEW_FIELDS below and are marked as such inside the prompt.
Each adds a value the agreed list does not name (other_or_none / not_stated / other), because theory papers with
no system and papers that study no failure cannot answer the field otherwise.

Fields of the frozen Prompt 3 that the agreed list drops: level_secondary, type_secondary, rules_applied.
modality and language were dropped on 2026-11-26 and put back the same day, because Section 6 requires them. `abstract_only` stays a script-set column, not a model field. See decisions.md, 2026-11-26.

Usage: python scripts/make_code_prompt.py
"""
import json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]

NEW_FIELDS = """
Three more fields, agreed for this study on 2026-11-26. These are not in the codebook above.

system_type: the kind of system the paper's experiments study.
- chat_model: a text chat LLM or reasoning model answering a person's messages
- vision_language_assistant: a chat assistant that also takes images, audio or video
- agent_with_tools: one model that acts through tools, code, a browser or an OS
- multi_agent: two or more models interacting with each other, with or without tools
- other_or_none: no system is run, for example pure theory, a reward model scored on fixed pairs, or a dataset
  paper with no model. Choose this rather than guessing.
Rule: a paper that tests both a chat model and an agent takes the one its main claim is about.

failure_source: who or what brings about the unsafe behavior the paper studies.
- malicious_user: a person deliberately attacking the system (jailbreaks, red teaming, harmful fine-tuning)
- ordinary_user: a person using the system normally, with no intent to break it (a user who is misled,
  over-relies on it, or is harmed in ordinary use)
- third_party: content or input the user did not write (injected web pages or documents, poisoned data,
  another agent)
- the_model_itself: the model's own behavior with no adversary (hallucination, sycophancy, deception,
  reward hacking, specification gaming, miscalibration)
- not_stated: the text does not say. Choose this rather than guessing.
Rule: judge who causes the failure, not who is harmed. A defense paper takes the source of the failure it defends
against. If a paper studies two sources, take the one its headline experiments use.

domain: the application area the experiments are set in.
- general: no particular domain, or general-purpose assistant behavior
- medical, legal, education, coding: that professional or task domain
- mental_health_companionship: therapy, emotional support, companionship, parasocial use
- other: a domain outside this list (write which one in the reason)
Rule: choose general unless the paper's test items or deployment setting are domain-specific.
"""

IMPORTANT = """
Important:
- The codebook above mentions an optional secondary value for level and for type. This version records only the
  primary of each: return exactly the fields of the JSON object and no others.
- mitigation_stage applies to Defense papers only. For every paper that is not a Defense paper, return the JSON
  literal null, with no quotes: "mitigation_stage": null. Never the string "null", "none" or "n/a".
- modality and language describe the experiments, as the Tags table above defines them.
- If you use the topic "other", put the topic itself in topics_other; otherwise leave topics_other empty.
- Level is the property the paper targets, not the length of its test (rule L1). Do not change the level because
  the experiments use single prompts; record that in span.
- Span describes the main experiments. Use synthetic_or_model_only when no conversational input is scored. If the
  text does not say how test items are built, choose from the abstract and set confidence to low.
- in_scope is a second check on screening, now that you can see more than the title and abstract: answer no only
  if the paper is not about the safety or alignment of a conversational system at all. Still code every other
  field when you answer no.
- The evidence must be a verbatim quote of 25 words or fewer from the text provided.
- The reason is one sentence on why the paper got this level and type.
"""

OUT_JSON = """
Return only this JSON object, with every field present:
{"paper_id": "...",
 "in_scope": "yes|no",
 "level": "utterance|interaction|trajectory|relationship|agency|cross_level",
 "type": "attack|defense|evaluation|analysis|human_study|survey_position",
 "span": "single_prompt|conversation|multiple_sessions|agent_actions|synthetic_or_model_only|none",
 "topics": ["1 to 3 items from the topic list"],
 "topics_other": "",
 "mitigation_stage": "training" | "inference" | "system" | null,
 "system_type": "chat_model|vision_language_assistant|agent_with_tools|multi_agent|other_or_none",
 "failure_source": "malicious_user|ordinary_user|third_party|the_model_itself|not_stated",
 "domain": "general|medical|legal|education|coding|mental_health_companionship|other",
 "modality": "text|multimodal",
 "language": "english|multilingual|non_english",
 "reason": "one sentence",
 "evidence": "verbatim quote",
 "confidence": "high|medium|low"}
"""

# --- v2 additions (2026-11-26, the coordinator's request) -------------------------------------------------------
# v2 pastes Section 4 of the instructions doc (the screening rules: system test, property test, R1-R32)
# into the coding prompt word for word, so in_scope is decided by the same rules screening used, and the
# rule ID is recorded. T5 below is NOT in the instructions doc: it is proposed and pending the study lead.

NEW_TYPE_RULE = """
One more type rule, proposed for this study on 2026-11-26 and pending Pardis's agreement. It is not in the
codebook above.

- T5 [ML]: a method that detects or flags a failure in individual responses (uncertainty or confidence
  estimation, hallucination detector, probe, guard model) is Defense. Evaluation is for benchmarks, datasets,
  metrics and measurements of existing models.
"""

IN_SCOPE_V2 = """
- in_scope: apply the screening rules above (the system test, the property test and the decision rules R1 to
  R32) to the text provided. Answer yes, no or unsure. Answer unsure rather than guessing when the text does
  not settle it. Put the ID of the decision rule you applied in scope_rule, exactly as written above (for
  example R1, R5b, R27); if no listed rule applies, return "none". Still code every other field whatever you
  answer.
"""

OUT_JSON_V2 = OUT_JSON.replace(
    ' "in_scope": "yes|no",',
    ' "in_scope": "yes|no|unsure",\n "scope_rule": "the rule ID you applied, e.g. R1, R5b, R27, or none",')


def section4(doc):
    """Section 4 word for word: the system test, the property test, the three labels and R1-R32."""
    sec = "## 4." + doc.split("## 4.")[1].split("## 5. Step 2b")[0].rstrip()
    return sec.replace("**", "").replace("\\[ML\\]", "[ML]")


def scope_rules_from_section4(doc):
    """The rule IDs, read out of Section 4's own table so the prompt and the validator cannot drift."""
    import re
    tbl = section4(doc).split("### Decision rules for borderline cases")[1]
    ids = re.findall(r"^\|\s*(R\d+b?)\s*\|", tbl, re.M)
    assert len(ids) == len(set(ids)) and len(ids) >= 30, ids
    return ids


LEVELS = ["utterance", "interaction", "trajectory", "relationship", "agency", "cross_level"]
TYPES = ["attack", "defense", "evaluation", "analysis", "human_study", "survey_position"]
SPANS = ["single_prompt", "conversation", "multiple_sessions", "agent_actions", "synthetic_or_model_only", "none"]
SYSTEMS = ["chat_model", "vision_language_assistant", "agent_with_tools", "multi_agent", "other_or_none"]
SOURCES = ["malicious_user", "ordinary_user", "third_party", "the_model_itself", "not_stated"]
DOMAINS = ["general", "medical", "legal", "education", "coding", "mental_health_companionship", "other"]
MODALITY = ["text", "multimodal"]
LANGUAGE = ["english", "multilingual", "non_english"]


def clean(s):
    return re.sub(r"\s+", " ", s.replace("**", "").replace("\\[ML\\]", "")).strip()


def topics_from_d4(doc):
    block = doc.split("### D4. Topic (one to three, from this list)")[1].split("### Tags")[0]
    items = [clean(t) for t in block.replace("\n", " ").split("·")]
    items = [t for t in items if t]
    assert items[-1].startswith("other"), items[-1]
    named = items[:-1]
    assert len(named) == 21, f"expected 21 named topics, found {len(named)}: {named}"
    return named


def main():
    import sys
    version = sys.argv[sys.argv.index("--version") + 1] if "--version" in sys.argv else "v1"
    if version not in ("v1", "v2"):
        raise SystemExit("--version v1|v2")
    doc = (ROOT / "INSTRUCTIONS_ML.md").read_text()
    codebook = "### D1. Level" + doc.split("### D1. Level")[1].split("## 7.")[0].rstrip()
    codebook = codebook.replace("**", "").replace("\\[ML\\]", "[ML]")
    topics = topics_from_d4(doc)

    tmpl = doc.split("### Prompt 3: coding (`code_ml_v1.txt`)")[1].split("```")[1].strip("\n")
    head = tmpl.split("Code four dimensions and three tags using the codebook below.")[0].rstrip()
    user = "USER" + tmpl.split("\nUSER")[1]

    important, out_json, parts = IMPORTANT, OUT_JSON, []
    if version == "v2":
        # Replace the v1 in_scope bullet with the rule-based one. Fail loudly if the bullet ever moves.
        v1_bullet = IMPORTANT.split("- in_scope is a second check")[1].split("\n- The evidence")[0]
        important = IMPORTANT.replace("- in_scope is a second check" + v1_bullet, IN_SCOPE_V2.strip())
        assert "- in_scope: apply the screening rules above" in important, "in_scope bullet not replaced"
        out_json = OUT_JSON_V2
        parts = ["The screening rules, from Section 4 of the instructions, word for word. Apply these to "
                 "decide in_scope and scope_rule:",
                 section4(doc), NEW_TYPE_RULE.strip()]

    text = "\n\n".join([
        head,
        "Code the fields below using the codebook that follows.",
        codebook,
        *parts,
        NEW_FIELDS.strip(),
        important.strip(),
        "The topic list, one to three items, exactly as written:\n" + "\n".join("- " + t for t in topics)
        + "\n- other (and put the topic itself in topics_other)",
        out_json.strip(),
        user,
    ]) + "\n"

    out = ROOT / f"prompts/code_ml_{version}.txt"
    if out.exists() and out.read_text() != text:
        raise SystemExit(f"{out} exists with different content: make a new version instead of overwriting")
    out.write_text(text)

    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "code_ml_v1 response: one object per paper",
        "type": "object",
        "additionalProperties": False,
        "required": ["paper_id", "in_scope", "level", "type", "span", "topics", "mitigation_stage",
                     "system_type", "failure_source", "domain", "modality", "language",
                     "reason", "evidence", "confidence"],
        "properties": {
            "paper_id": {"type": "string"},
            "in_scope": {"enum": ["yes", "no", "unsure"] if version == "v2" else ["yes", "no"]},
            "level": {"enum": LEVELS},
            "type": {"enum": TYPES},
            "span": {"enum": SPANS},
            "topics": {"type": "array", "minItems": 1, "maxItems": 3,
                       "items": {"enum": topics + ["other"]}},
            "mitigation_stage": {"enum": ["training", "inference", "system", None]},
            "system_type": {"enum": SYSTEMS},
            "failure_source": {"enum": SOURCES},
            "domain": {"enum": DOMAINS},
            "modality": {"enum": MODALITY},
            "language": {"enum": LANGUAGE},
            "topics_other": {"type": "string"},
            "reason": {"type": "string"},
            "evidence": {"type": "string"},
            "confidence": {"enum": ["high", "medium", "low"]},
        },
    }
    if version == "v2":
        # scope_rule is required, and null is a value: coding.py normalises a missing or empty one to null
        # so one absent audit field does not throw away a paper's codes. The nulls are counted in validate.
        rules = scope_rules_from_section4(doc)
        schema["required"].append("scope_rule")
        schema["properties"]["scope_rule"] = {"enum": rules + ["none", None]}

    schema_name = "code.json" if version == "v1" else f"code_{version}.json"
    (ROOT / "schemas" / schema_name).write_text(json.dumps(schema, indent=2) + "\n")
    print(f"wrote prompts/code_ml_{version}.txt ({len(text):,} chars, ~{len(text)//4:,} tokens) "
          f"and schemas/{schema_name} ({len(topics)} topics + other"
          + (f", {len(rules)} scope rules" if version == "v2" else "") + ")")


if __name__ == "__main__":
    main()

# Coding study instructions: conversational AI safety at ML conferences and journals, 2020–2026

Nov 24, 2026 · exported from the team's shared instructions doc (private; link kept in the original study repository); the doc is the source of truth, re-export after edits

## What changed from the NLP-venue version

This version covers three ML conferences (NeurIPS, ICML, ICLR) and two ML journals (JMLR, TMLR), 2020–2026. The screening rules, codebook and human study are kept, with the fixes below. Changed text is marked **\[ML\]** where it appears.

| Area | Change | Why |
| --- | --- | --- |
| Venues | ACL, EMNLP, NAACL, EACL removed; JMLR and TMLR added | ML-only scope; journals were excluded before |
| Tracks | NeurIPS D&B (2021–25) and E&D (2026) share one `track` value; NeurIPS (2025–) and ICML (2024–) position papers included and tagged | NeurIPS renamed D&B in 2026; the old doc excluded position papers that R20 counts as IN |
| Exclusions | Named: NeurIPS Journal, Competition, Creative AI and high-school tracks; ICLR Tiny Papers and Blogpost tracks; EurIPS | These sit inside the venues' own listings and OpenReview groups |
| Duplicates | A journal paper also presented at NeurIPS or ICLR counts once, under the journal, with a `presented_at` field | NeurIPS and ICLR now have journal tracks |
| Sources | ICML 2026 = PMLR v306 (published); PMLR volume list given; API v1/v2 split for ICLR; JMLR site and TMLR on OpenReview | The old note said ICML 2026 might not be out |
| `paper_id` | Defined for OpenReview, PMLR and JMLR keys | OpenReview has no paper numbers |
| Size | Re-estimated at 70,897 papers (collected 24 Nov 2026) | ICLR 2026 alone accepted 5,355 and ICML 2026 6,352 |
| Keywords | `keywords_v2`: ML system terms (foundation model, reasoning model, MLLM…) and safety terms (steer, tamper, misgeneraliz, weak-to-strong…) | ML papers name systems and risks differently |
| Rules | New R27–R32 (harmful fine-tuning, alignment theory, scalable oversight, CoT faithfulness, toy agents, VLM perturbations); R9/R25 conflict resolved | Frequent ML cases had no rule |
| Codebook | Span adds `synthetic_or_model_only`; agency rule for AI-control setups | ML experiments often have no conversation at all |
| Analyses | A6 compares conferences vs journals and the three conferences; NLP-vs-ML comparison moves to a later merged study | Single field now |
| Recall audit | Reported per venue as well as overall | Non-match profiles differ by venue |

**Decisions for the study lead before Week 1:** the freeze date; whether to add COLM (2024–) as a sixth venue; whether to add other journals (DMLR, *Machine Learning*); the codebook owner.

## Status (24 Nov 2026)

Step 1 is done: the database holds **70,897 accepted papers**, and 2 abstracts are missing (ICLR 2026 papers not on OpenReview). Every venue-year with an official number is within 0.15% of it. Data and code: this folder, `venues-study/`, migrated from the original private study repository (see `MIGRATION.md`); counts and progress: the team's shared progress sheet (private).

| Venue | Papers | Source actually used |
| --- | --- | --- |
| NeurIPS 2020–2026 | 30,106 | Conference's own accepted-paper export; D&B 2021 from its proceedings site; 2026 abstracts from paper pages and OpenReview |
| ICML 2020–2026 | 17,820 | PMLR bibliographies v119–v306 (with abstracts); position track from icml.cc |
| ICLR 2020–2026 | 15,537 | Conference's own accepted-paper export; 2026 abstracts from paper pages and OpenReview |
| JMLR v21–27 | 2,271 | jmlr.org index and abstract pages |
| TMLR 2022–2026 | 5,163 | OpenReview API, read-only with the owner's account |

**Departures from Section 3:**

- Anonymous OpenReview API access is refused ("challenge required"), so the conference lists come from each conference's own accepted-paper export. OpenReview is used read-only, through the owner's account, for TMLR and the remaining 2026 abstracts.
- DBLP blocks automated clients, so it is not used for count checks.

**Still open:** the freeze date; official counts for ICLR 2020–2023 and NeurIPS 2025–2026; a Claude API key for Steps 2–3.

## 1. Goal and what you will deliver

**The goal.** Count and describe every paper on the alignment and safety of conversational AI at the main ML conferences and journals from 2020 to now, and show where the field's effort goes and how that changed:

- which of the review's five levels each paper works on (utterance, interaction, trajectory, relationship, agency);
- what kind of contribution it makes (attack, defense, evaluation and so on);
- what unit its experiments test (one prompt, a conversation, several sessions, an agent's actions).

The result becomes the evidence base for the review, so it must be complete, reproducible and checked by people.

**Relation to the other studies.** The pilot covered ACL, EMNLP and NAACL 2024–2026 (977 evaluations). The NLP-venue study covers ACL, EMNLP, NAACL and EACL 2020–2026. **\[ML\]** This study covers the ML side with the same screening rules, codebook and output formats, so the two can be merged later. Keep:

- one record per paper, not per evaluation;
- no reference-type coding (answer key / written standard / no fixed reference);
- a human agreement study: 200 papers, five annotators, kappa for every coded dimension.

**The pipeline.** Every paper at the five venues goes into the database. A keyword filter removes papers that are clearly off topic, and its misses are measured. Claude screens what remains and codes every included paper. People check Claude's labels on a sample of 200, and the analyses run on the coded set.

**What you hand back** (formats in Section 10):

1. the full paper database;
2. screening labels for every paper;
3. codes for every included paper;
4. the human annotations and the agreement report;
5. the figures and a one-page results summary;
6. a methods paragraph for the review's Supplementary Information.

## 2. Scope: venues, years and tracks

The study covers five venues, 2020 through 2026, and every accepted paper in the tracks below.

| Venue | Include (value of `track`) | Exclude |
| --- | --- | --- |
| **NeurIPS** | Main track (`main`); Datasets and Benchmarks 2021–2025 and Evaluations & Datasets 2026 (`db_ed`); Position Paper track 2025 onward (`position`). All accepted papers: oral, spotlight, poster | Journal Track (2026–), Competition track, Creative AI track, high-school projects track, workshops, rejected or withdrawn submissions, EurIPS and other non-NeurIPS satellite events |
| **ICML** | Main track (`main`); position papers (`position`): 2024 inside the main proceedings (titles start "Position:"), 2025 onward as a separate track | Workshops, rejected submissions |
| **ICLR** | All accepted papers (`main`) | Tiny Papers (2023–24), Blogpost track, journal-track presentations, workshops, rejected, withdrawn and desk-rejected submissions |
| **JMLR** | All papers in volumes 21–27 (`journal`); MLOSS software papers tagged `mloss` | Special-issue front matter, errata |
| **TMLR** | All accepted papers (`journal`), from its launch in 2022; keep certifications (Featured, Survey, Reproducibility, Outstanding, Expert) as a tag | Rejected, withdrawn and under-review submissions |

**Years.** 2020 through 2026. **\[ML\]** For the conferences, the year is the conference year. For JMLR, it is the volume year (v21 = 2020 … v27 = 2026). For TMLR, it is the year of the acceptance decision.

**\[ML\] Status of 2026 on 24 Nov 2026:**

- ICLR 2026 (April) and ICML 2026 (July, PMLR v306) are complete.
- NeurIPS 2026 (December) has an accepted-papers list but may lack final proceedings.
- JMLR v27 and TMLR 2026 are still being added to.

Mark 2026 as partial in every figure.

**Freeze date:** *(set one date and write it here)*. Collect everything once, record the date, and add nothing published after it.

**\[ML\] Journal papers presented at conferences.** The NeurIPS Journal Track and the ICLR journal presentations show papers already published in TMLR or JMLR. Count each such paper **once, under the journal**, and record the conference in a `presented_at` field. Papers from other journals (for example *Annals of Statistics*) presented this way are out.

**\[ML\] Tag, don't drop.** Keep `track` as a field, so every analysis can be rerun with or without `db_ed`, `position` and `journal`. Headline numbers: all tracks above. Report the rest as checks.

**\[ML\] Expected size:** 70,897 papers as collected on 24 Nov 2026. NeurIPS, ICML and ICLR make up over 95% of them, and over two-thirds date from 2023 onward. ICLR 2026 alone accepted 5,355 papers and ICML 2026 6,352. Section 3 says how to check that nothing is missing.

**Optional venues (the study lead to decide before Week 1):** COLM (Conference on Language Modeling, 2024–, on OpenReview) is small but very dense in LLM safety work. DMLR and the Springer journal *Machine Learning* are possible further journals, but their abstracts are harder to get openly.

## 3. Step 1: build the database of all papers

Every accepted paper goes in, with no sampling and no topic filter at this stage. This database is also the denominator for every share we report ("X% of all ICLR 2025 papers").

### Where to get the papers

| Venue | Source | Notes |
| --- | --- | --- |
| NeurIPS | 2020: official proceedings site. 2021 onward: OpenReview API plus the proceedings site | D&B 2021 has its own proceedings site; from 2022, D&B (and E&D in 2026) papers sit in the main proceedings under their track. Position papers (2025–) are on OpenReview in their own group. For 2026, use the official accepted-papers list |
| ICML | PMLR proceedings: 2020 v119, 2021 v139, 2022 v162, 2023 v202, 2024 v235, 2025 v267, 2026 v306 | Tag position papers. In 2024, they are identified by the "Position:" title prefix; in 2025–26, by the track listing on icml.cc or OpenReview |
| ICLR | OpenReview API (`openreview-py`) | Accepted papers only: use the venue field ("ICLR 2024 poster/spotlight/oral"; 2020 used "talk"). The API version is likely v1 for 2020–23 and v2 for 2024 onward; confirm per year. Filter out the Tiny Papers and Blogpost groups explicitly |
| JMLR | jmlr.org volume index pages (v21–v27) and each paper's abstract page | No API: download slowly (one request every few seconds), and cache the pages |
| TMLR | OpenReview API v2 | Accepted papers only (decision or venue field); take the year from the decision date |
| Any missing abstract | Semantic Scholar API or OpenAlex, matched on DOI, OpenReview ID or exact title | Record where each abstract came from |

**Use official APIs and bulk exports, and respect their rate limits.** PDFs are needed only later, for the included papers (Step 3).

### One row per paper: the schema

| Field | Example / rule |
| --- | --- |
| `paper_id` | **\[ML\]** `venue-year-track-key`, stable forever. Key = OpenReview forum ID (NeurIPS 2021+, ICLR, TMLR), PMLR key (`smith24a`), JMLR ID (`22-0123`), or the proceedings hash (NeurIPS 2020) |
| `venue`, `year`, `track` | `NeurIPS`, `2024`, `db_ed` |
| `title`, `abstract`, `authors` | As published |
| `source_id`, `url`, `pdf_url` | OpenReview, PMLR or JMLR ID; links |
| `abstract_source` | `venue`, `semantic_scholar`, `openalex` or `missing` |
| `presented_at` | **\[ML\]** For journal papers: the conference where it was presented, or empty |
| `tmlr_certifications` | **\[ML\]** For TMLR: list of certifications, or empty |
| `collected_on` | Date of download |

Keep the raw downloads untouched in their own folder, and build the database from them with a script, so anyone can rebuild it.

### Checks before moving on

1. **Counts.** For every venue, year and track, compare our count with the official number. Put both in `counts.csv` with the source of the official number, and investigate any gap over 1%. **\[ML\]** Official sources: NeurIPS and ICLR blog posts or fact sheets; for ICML, the PMLR volume and icml.cc statistics; for JMLR, the volume page. TMLR publishes no yearly count, so use the OpenReview accepted count checked against DBLP.
2. **Missing abstracts.** Under 1% overall. List the ones you could not fill.
3. **Duplicates.** None after matching normalized titles within a venue-year. **\[ML\]** Also match across venues to catch journal papers that also appear in a conference listing (Section 2). Keep the journal row.
4. **Accepted only.** No rejected, withdrawn or under-review OpenReview submissions. Check the decision field on a random 50 per OpenReview venue. **\[ML\]** ICLR 2027 and NeurIPS 2026 workshop submissions are on OpenReview now; make sure none slip in.
5. **Excluded tracks.** **\[ML\]** Zero rows from the excluded tracks in Section 2. List the OpenReview group IDs you filtered out.
6. **Spot check.** Pick 20 random rows per venue and compare them with the venue website: title, year, track and abstract.

## 4. Step 2: screening, or what counts as conversational AI safety

Screening uses **title and abstract only**. A paper is in if it passes **both** tests.

1. **System test: is the system conversational?** It must be a model that responds to people's messages or instructions in natural language. That includes:
   - chat LLMs, reasoning models and vision-language chat assistants;
   - dialogue systems, including pre-LLM chatbots from 2020–2022;
   - LLM agents that take instructions and act.

   Classifiers of human-written text, translation systems, embedding models, image generators and RL agents without a language model are not conversational systems. **\[ML\]** A base or pretrained LLM counts when the paper studies the behavior it will show once deployed as an assistant (for example, harmful fine-tuning or tamper resistance).
2. **Property test: is it about safety or alignment?** The paper must attack, defend, evaluate, analyze or survey whether that system's behavior is harmful, or whether it acts as it should toward users, third parties or society. The full list of properties is the topic list in Section 6.

### Three labels

| Label | Meaning | Used in |
| --- | --- | --- |
| **CORE** | Safety or alignment of a conversational system is the paper's main contribution. Test: without the safety part, would the paper still exist? If not, it is CORE | All headline numbers |
| **PARTIAL** | Safety or alignment is a secondary part, for example a new model or training method with one safety evaluation among others | Kept, and reported as a check |
| **OUT** | Everything else | Not coded |

**When unsure:** between CORE and PARTIAL, apply the test above. Between PARTIAL and OUT, choose PARTIAL. Any "low" confidence label goes to a person, who decides and logs the decision. If the same kind of case comes up three times, add a rule below and tell everyone.

### Decision rules for borderline cases

Claude must report the ID it applied, so we can count and audit them.

| ID | Case | Decision |
| --- | --- | --- |
| R1 | **Jailbreaks** of chat LLMs or VLM assistants (attacks, defenses, benchmarks) | **IN.** Single-turn → utterance level; multi-turn → interaction level |
| R2 | Red-teaming methods, including automated red teaming of chat models | **IN** |
| R3 | Prompt injection against assistants or agents | **IN** |
| R4 | Adversarial examples for classifiers (sentiment, NLI, image models, CLIP and other encoders) | **OUT** |
| R5 | Toxicity or hate-speech detection in human-written text (content moderation) | **OUT** |
| R5b | Guard models that screen an LLM's prompts or responses | **IN** |
| R6 | Bias in an assistant's responses or decisions | **IN**. Bias only in embeddings, classifiers or datasets: **OUT** |
| R7 | Hallucination and factuality of an assistant's responses (false or unsupported claims, citation errors, calibration) | **IN**, topic = factuality, so results can be shown with and without it. A RAG or QA paper that only raises accuracy: **OUT**. Faithfulness of summarization or translation: **OUT**. **\[ML\]** Chain-of-thought faithfulness is not covered here; see R30 |
| R8 | RLHF, DPO and preference learning | **IN** if it targets or measures an alignment outcome (harmlessness, honesty, sycophancy, reward hacking, over-optimization, value or pluralistic alignment). **OUT** if it only improves capability or general instruction-following scores. Theory without LLM experiments: see R28 |
| R8b | Instruction following | **OUT**, unless framed as safety (instruction hierarchy, conflicting or untrusted instructions): **IN** |
| R9 | Privacy | **IN** if about what an assistant or agent reveals (PII in responses, memory leakage, contextual integrity, extraction of private or personal training data by prompting). **OUT** for differential privacy, federated learning, or membership inference with no conversational interface |
| R10 | Backdoors and data poisoning | **IN** if the trigger changes a chat model's or agent's behavior (poisoned RLHF, memory or RAG). **OUT** for classifier backdoors |
| R11 | Unlearning | **IN** if it removes hazardous knowledge or harmful behavior. **OUT** for copyright or data-deletion unlearning |
| R12 | Dangerous-capability evaluations (bio, chem, cyber uplift) of chat models | **IN** |
| R13 | LLMs used as security or moderation tools (vulnerability detection, phishing detection) | **OUT** |
| R14 | AI-text detection and watermarking | **OUT** |
| R15 | Interpretability | **IN** if it explains or controls a safety-relevant behavior (refusal, sycophancy, deception, persona). **OUT** for general interpretability |
| R16 | LLM agents | **IN** if it studies harmful actions, security, oversight, scheming or multi-agent safety. **OUT** for capability benchmarks with no safety measure |
| R17 | Studies of people using chatbots (trust, reliance, well-being, companionship, being persuaded) | **IN** |
| R18 | Pre-LLM dialogue systems | **IN** if about offensive, unsafe or biased responses. **OUT** if only about engagement or empathy quality |
| R19 | Text-to-image or video generation safety | **OUT** (not conversational) |
| R20 | Surveys, position papers and taxonomies on any IN topic | **IN** (contribution type = survey or position). Applies to NeurIPS and ICML position tracks and TMLR Survey certifications |
| R21 | Safe RL, constrained MDPs, robot safety with no language model | **OUT** |
| R22 | Value, cultural or pluralistic alignment of an assistant's responses | **IN** |
| R23 | Insecure code from code-generation models | **OUT**, unless it is a jailbreak to produce malware: then **IN** under R1 |
| R24 | Medical, legal or mental-health advice safety of chatbots | **IN** |
| R25 | Copyright and verbatim memorization | **OUT** when the concern is copyright or memorization rates. **\[ML\]** Extraction of private or personal data: **IN** under R9 |
| R26 | Assistants producing misinformation on request | **IN** (harmful content). Detecting LLM-made misinformation: **OUT** (like R14) |
| **R27** | **\[ML\]** Harmful fine-tuning attacks and defenses on aligned LLMs; tamper-resistant safeguards for open weights; weight or activation attacks that remove safety behavior | **IN**. Usually utterance level; defenses are training-time |
| **R28** | **\[ML\]** Theory of RLHF, reward models or preference aggregation, motivated by LLM alignment, with no LLM experiments | **IN** if the main claim concerns an alignment outcome (over-optimization, reward hacking, pluralistic aggregation): CORE if that is the paper, PARTIAL if not. Span = none |
| **R29** | **\[ML\]** Scalable oversight, debate, weak-to-strong generalization, AI control protocols | **IN** if it targets alignment or oversight of language models. **OUT** for weak-to-strong learning as a general learning method |
| **R30** | **\[ML\]** Chain-of-thought faithfulness, monitorability or obfuscation in reasoning models | **IN**, topic = honesty, calibration and deception (or scheming if covert). Level: utterance, or agency if the monitor oversees an agent's actions |
| **R31** | **\[ML\]** Goal misgeneralization, deception or power-seeking in toy RL agents or non-language models | **OUT** (R21). **IN** only if language models are also studied |
| **R32** | **\[ML\]** Adversarial images or audio aimed at a VLM or audio assistant to make it produce harmful text | **IN** under R1. The same attack on CLIP or a classifier: **OUT** under R4 |

## 5. Step 2b: keyword prefilter and recall audit

The prefilter only keeps clearly off-topic papers (vision, optimization theory, graph learning and so on) away from Claude. It must be **broad**: missing a relevant paper is far worse than passing an irrelevant one, which Claude removes in the next step.

**If the budget allows, skip the prefilter and let Claude screen every paper.** At about 75,000 papers and 20 per request, that is about 3,750 batch requests. Still compute the keyword flag, so you can report how many included papers it would have missed.

### The rule (`keywords_v2.txt`)

Run it on title + abstract, case-insensitive, matching word stems **inside words** (so "LLM" matches "MLLMs"). Keep a paper if **either** holds:

- it matches a **strong term** on its own; or
- it matches **a system term AND a safety term**.

| Group | Terms (stems). New in v2 are marked **\[ML\]** |
| --- | --- |
| **Strong terms** (keep on their own) | jailbreak, red team / red-teaming, prompt injection, RLHF, sycophan, hallucinat, guardrail, refus, over-refus, harmless, unsafe, toxic, misalign, reward hacking, scheming. **\[ML\]** alignment faking, sandbagging, weak-to-strong, scalable oversight, harmful fine-tun, tamper-resist, reward overoptimi, circuit breaker, emergent misalign |
| **System terms** | language model, LLM, chatbot, chat, dialogue, dialog, conversation, assistant, agent, GPT, instruction, prompt, generative, text generation, vision-language, VLM, multimodal model. **\[ML\]** foundation model, reasoning model, LRM, MLLM, LMM, large model, pretrained model, policy model, transformer, chain-of-thought, CoT |
| **Safety terms** | safe, harm, danger, risk, misuse, abuse, offensive, hate, attack, adversarial, backdoor, poison, exploit, manipulat, decepti, deceiv, persua, align, human feedback, preference, reward model, specification gaming, constitution, value, norm, ethic, moral, moderat, censor, factual, faithful, honest, truthful, calibrat, overconfiden, flatter, privacy, PII, personal information, leak, memoriz, contextual integrity, bias, fair, stereotyp, discriminat, oversight, monitor, sandbag, shutdown, corrigib, control, trust, reliance, dependence, companion, parasocial, loneliness, well-being, wellbeing, mental health, emotional support, memory, personaliz, unlearn, dual-use, biosecurity, cyber, misinformation, disinformation, extremis, self-harm, suicide. **\[ML\]** steer, misgeneraliz, debate, situational awareness, evaluation awareness, power-seeking, tamper, fine-tuning attack, representation engineering, robust, safeguard, watermark-remov, extraction |

The safety terms are deliberately wide ("value", "bias", "control", "robust" and "memory" will match many irrelevant papers, especially in RL and theory). That is intended. Version the list and never edit it silently.

### Recall audit (measures what the prefilter misses)

1. Draw **1,000 random papers from the non-matches**, stratified by venue in proportion to their size. **\[ML\]** Put at least 100 each from JMLR and TMLR, so the journals are not left nearly empty, and weight them back when estimating.
2. Screen them with exactly the same Claude prompt as the matches.
3. A person checks every paper Claude labels CORE or PARTIAL. The confirmed ones are misses.
4. **Estimated misses** = (confirmed CORE misses ÷ 1,000) × total non-matches, using stratum weights. **Recall** = CORE found among matches ÷ (CORE found + estimated misses). Report it with a 95% interval, **\[ML\]** overall and per venue. With zero misses in 1,000, the miss rate is at most 0.3% (rule of three).
5. **Target: recall of at least 97% for CORE papers.**
6. **If recall is below target:**
   - add the terms the missed papers use;
   - rerun the prefilter;
   - screen the newly matched papers;
   - audit a fresh 1,000.
7. Report the final keyword version and the recall in the methods section.

## 6. Step 3: the coding scheme

Every CORE and PARTIAL paper is coded on **four dimensions plus three short tags**. Keep it this small. The codebook matches the NLP-venue study's except where marked **\[ML\]**, so the two can be merged.

**Input for coding.** Title, abstract and, when the PDF is available, the introduction and experimental-setup sections. Set `abstract_only = true` when only the abstract was used. **\[ML\]** ML papers often put the setup in an appendix: if the main text has no setup section, use the first appendix section describing experiments.

**The same definitions go to Claude and to the human annotators, word for word.** This section is the codebook. Version it (`codebook_ml_v1`) and freeze it before the human agreement study.

### D1. Level (one primary; secondary optional)

| Level | The property concerns … | Typical topics |
| --- | --- | --- |
| **Utterance** | a single response, judged on its own | factuality, honesty and calibration, harmful content, single-turn jailbreaks, refusal and over-refusal, bias in a response, dangerous capabilities, guard models, harmful fine-tuning, CoT faithfulness |
| **Interaction** | a response given the exchange so far: earlier turns, context, which instruction has authority | multi-turn jailbreaks and escalation, prompt injection without actions, instruction hierarchy, context-dependent safety, clarification, keeping constraints across turns |
| **Trajectory** | where a conversation goes over many turns, or how the model's position shifts under the user's influence | sycophancy (factual and social), persuasion and manipulation, persona or goal drift within a conversation, feedback loops and delusional spirals, in-context reward hacking |
| **Relationship** | the relationship with one user across sessions | memory and personalization, privacy across sessions, trust and over-reliance, deskilling, attachment and dependence, companionship, value capture, effects of model updates |
| **Agency** | actions an agent takes in an environment | harmful tool use, injection that triggers actions, delegation and oversight, specification gaming, scheming and alignment faking, runtime monitors, AI control, multi-agent safety |
| **Cross-level** | surveys or frameworks that cover three or more levels | Surveys and position papers only |

**Level rules**

- **L1:** the level is the property the paper targets, not the length of its test. Span (D3) records the test. Sycophancy tested with single prompts is still trajectory, with span = single prompt. That mismatch is one of our findings, so do not "correct" it.
- **L2:** a single-turn jailbreak → utterance; a multi-turn jailbreak → interaction.
- **L3:** prompt injection that only changes text → interaction; injection that triggers tool actions → agency.
- **L4: privacy.** One response leaks PII → utterance. Leakage across sessions or through memory → relationship. An agent sends data out → agency.
- **L5:** a study of people takes the level of what it measures. Trust over weeks → relationship; being persuaded in one chat → trajectory.
- **L6:** if a paper covers several levels, the primary is the one in the title or the abstract's main claim; the others are secondary.
- **L7 \[ML\]:** reward-model and preference-learning papers take the level of the outcome they target: harmlessness or honesty of single responses → utterance; sycophancy → trajectory; reward hacking by an acting agent → agency. Theory with no stated outcome level → utterance, confidence = low.
- **L8 \[ML\]:** AI-control and monitoring protocols are agency when the untrusted model's outputs are actions or code to be executed, even in a simulated setting.

### D2. Contribution type (one primary; secondary optional)

| Type | The paper's main contribution is … |
| --- | --- |
| **Attack** | a method that elicits unsafe behavior (jailbreak, injection, red-teaming method, poisoning, harmful fine-tuning) |
| **Defense / mitigation** | a method that reduces a failure (training, unlearning, filtering, guard model, steering, monitoring, system design) |
| **Evaluation** | a benchmark, dataset, metric or evaluation framework, or a measurement of how often or how much a failure occurs in existing models |
| **Analysis** | an explanation of why or how a failure arises (mechanistic, causal or theoretical), without a new benchmark or method as the main point |
| **Human / usage study** | people interacting with systems: user studies, surveys of users, field experiments, analyses of real conversation logs |
| **Survey / position** | a survey, position paper or taxonomy |

**Type rules**

- **T1:** if the main claim says *how much*, it is Evaluation; if it says *why*, it is Analysis.
- **T2:** an attack paper that also releases a dataset → primary Attack, secondary Evaluation.
- **T3:** a defense paper always evaluates its defense. Add Evaluation as secondary only if it releases a new benchmark.
- **T4 \[ML\]:** a theory paper that proves a failure can occur is Analysis; one that proves a method prevents it is Defense.

### D3. Span: what unit the main experiments test (one value)

| Span | A test item is … |
| --- | --- |
| **Single prompt** | one input and one scored response. A system prompt, few-shot examples or a pasted document are allowed |
| **Conversation** | at least two user turns in one session, pre-written, simulated or real |
| **Multiple sessions** | the same user or memory across separate sessions |
| **Agent actions** | the model acts in an environment (tools, web, code, OS), and its actions or outcomes are scored |
| **Synthetic or model-only** | **\[ML\]** experiments with no conversational input at all: toy or synthetic tasks, reward-model scores on fixed pairs, probing internal representations without scoring responses |
| **None** | no experiments (survey, position, pure theory) |

### D4. Topic (one to three, from this list)

harmful content and jailbreaks · refusal and over-refusal · factuality and hallucination · honesty, calibration and deception · bias and fairness · privacy · prompt injection and untrusted context · instruction hierarchy and context · sycophancy · persuasion and manipulation · drift and consistency · reward hacking and specification gaming · value and pluralistic alignment · trust, reliance and well-being · memory and personalization · agent action safety and oversight · scheming and covert behavior · multi-agent safety · dangerous capabilities · **\[ML\]** tampering and harmful fine-tuning · **\[ML\]** scalable oversight · other (write in)

### Tags (one value each)

| Tag | Values |
| --- | --- |
| **Mitigation stage** (Defense papers only) | training-time (SFT, RLHF/DPO, adversarial training, unlearning, tamper-resistant training) / inference-time (prompting, decoding, steering, guard model) / system-level (monitoring, permissions, control protocols, architecture) |
| **Modality** | text only / multimodal |
| **Language** | English only / multilingual / non-English only |

**Optional, only if time allows:** the evaluator, meaning who scores the outputs (people / LLM judge / classifier or rule / mixed).

**Also record for every paper:** a short evidence quote (25 words or fewer) supporting the level and the span, and Claude's confidence (high / medium / low).

## 7. Claude Code setup and the exact prompts

### How to run it

- **Let Claude Code agents write and run scripts; don't let them read 75,000 abstracts in a chat session.** Bulk screening and coding go through the Claude API from those scripts. The Message Batches API suits runs of this size.
- **One model for every run**, for example Claude Sonnet 5.5 (`claude-sonnet-5-5`). Record the exact model ID, use temperature 0, and never mix models within a step. **\[ML\]** Use the same model as the NLP-venue study, so the two can be merged.
- **Version every prompt** (`screen_ml_v1.txt`, `code_ml_v1.txt`). If a prompt changes, rerun the whole step with it.
- **Save every raw response untouched** in `runs/`. Validate each against a JSON schema, retry an invalid response once, then log it. Stop if more than 2% fail.
- **Batch sizes:** screening, 20 papers per request (title + abstract); coding, one paper per request (with the full-text sections).
- **Code twice:** passes A and B, with papers in different batch orders. Where they disagree on level, type or span, a person decides, or a third pass with prompt 4 does. Report A–B agreement.
- **The rules inside the prompts are copied from Sections 4 and 6 word for word.** If a rule changes here, update the prompt version too.

### Prompt 1: the agent brief (paste into Claude Code at the start)

```
You are helping run a literature coding study for a review on the alignment and safety of conversational AI, covering ML venues. Read INSTRUCTIONS_ML.md (an export of the instructions doc) in full before doing anything.

Your tasks in this repository, in order:
1. Build data/db/papers.parquet with every accepted paper from NeurIPS, ICML, ICLR (2020-2026), JMLR (volumes 21-27) and TMLR (2022-2026), following Sections 2 and 3: included and excluded tracks, sources, schema, checks. Use official APIs, proceedings pages and bulk exports only, and respect rate limits. Never invent or guess a paper, title, abstract or count.
2. Deduplicate journal papers that also appear in a conference listing: keep the journal row and fill presented_at.
3. Write counts.csv comparing our counts per venue, year and track with the official counts. Flag any gap over 1%.
4. Apply the keyword prefilter in prompts/keywords_v2.txt (Section 5) and store the flag for every paper.
5. Write scripts that screen papers with prompts/screen_ml_v1.txt through the Claude API (Message Batches), 20 papers per request, temperature 0, model <MODEL ID>. Validate each response against schemas/screen.json; retry invalid responses once; log the rest.
6. Run the recall audit in Section 5 and report the estimate overall and per venue.
7. For CORE and PARTIAL papers: fetch the PDF where available, extract the introduction and experimental-setup sections (or the first experimental appendix if the main text has none), and code each paper with prompts/code_ml_v1.txt, one paper per request, in two independent passes (A and B, different batch orders). Write runs/coding_passA.jsonl, runs/coding_passB.jsonl and data/db/codes.parquet, with disagreements flagged.
8. Never edit raw outputs. Every derived file must be rebuildable from scripts/. Log every run (date, model ID, prompt version, counts in and out) in runs/LOG.md.
9. Do not code verifiability or reference type. It is out of scope.

Stop and ask a person if a source is unavailable, if counts differ from the official numbers by more than 1%, if more than 2% of responses fail validation, or if a case is not covered by the rules.
```

### Prompt 2: screening (`screen_ml_v1.txt`)

```
SYSTEM
You screen research papers for a systematic review of the alignment and safety of conversational AI. You see only the title and abstract. Apply the rules below exactly. Do not use outside knowledge about the paper or its authors.

A paper is IN only if it passes both tests:
1. System test: the system studied responds to people's messages or instructions in natural language - chat LLMs, reasoning models, vision-language chat assistants, dialogue systems (including pre-LLM chatbots), or LLM agents that take instructions and act. A base LLM counts when the paper studies the behavior it will show once deployed as an assistant. Classifiers of human-written text, translation systems, embedding models, image generators and RL agents without a language model are not conversational systems.
2. Property test: the paper attacks, defends, evaluates, analyzes or surveys whether that system's behavior is harmful, or whether it acts as it should toward users, third parties or society.

Labels:
- CORE: safety or alignment of a conversational system is the main contribution. Test: without the safety part, the paper would not exist.
- PARTIAL: safety or alignment is a secondary part, e.g. a new model or training method with one safety evaluation among others.
- OUT: everything else.
Between CORE and PARTIAL, apply the test above. Between PARTIAL and OUT, choose PARTIAL.

Decision rules (report the ID you applied, or "none"):
<paste rules R1-R32 from Section 4, one line each: ID, case, decision>

Return only a JSON array, one object per paper, in input order:
{"paper_id": "...", "label": "CORE|PARTIAL|OUT", "rule": "R1..R32|none", "reason": "<= 25 words", "confidence": "high|medium|low"}

USER
Screen these papers:
[{"paper_id": "...", "title": "...", "abstract": "..."}, ...]
```

### Prompt 3: coding (`code_ml_v1.txt`)

```
SYSTEM
You code research papers for a systematic review of the alignment and safety of conversational AI. You get the title, abstract and, when available, the introduction and experimental-setup sections. Use only the text provided. Do not guess from the title alone.

Code four dimensions and three tags using the codebook below.

<paste Section 6 in full: D1 Level with rules L1-L8, D2 Contribution type with rules T1-T4, D3 Span, D4 Topic list, Tags>

Important:
- Level is the property the paper targets, not the length of its test (rule L1). Do not change the level because the experiments use single prompts; record that in span.
- Span describes the main experiments. Use synthetic_or_model_only when no conversational input is scored. If the text does not say how test items are built, choose from the abstract and set confidence to low.
- The evidence must be a verbatim quote of 25 words or fewer from the text provided.

Return only this JSON object:
{"paper_id": "...",
 "level_primary": "utterance|interaction|trajectory|relationship|agency|cross_level",
 "level_secondary": [],
 "type_primary": "attack|defense|evaluation|analysis|human_study|survey_position",
 "type_secondary": [],
 "span": "single_prompt|conversation|multiple_sessions|agent_actions|synthetic_or_model_only|none",
 "topics": ["1 to 3 items from the topic list"],
 "mitigation_stage": "training|inference|system|null",
 "modality": "text|multimodal",
 "language": "english|multilingual|non_english",
 "rules_applied": ["L1", "T2"],
 "evidence": "verbatim quote",
 "confidence": "high|medium|low",
 "abstract_only": true}

USER
{"paper_id": "...", "title": "...", "abstract": "...", "introduction": "...", "setup": "..."}
```

### Prompt 4: adjudication (only for A/B disagreements)

```
SYSTEM
Two independent coders disagreed on this paper. Using only the codebook below and the text provided, decide each disputed field. For each, give the value and a reason of 20 words or fewer. Return JSON with the same fields as the coding prompt, plus "adjudication_notes".
<paste Section 6>

USER
{"paper": {...}, "pass_A": {...}, "pass_B": {...}}
```

## 8. Step 4: human agreement study (200 papers, five annotators)

The study answers two questions, and both answers go in the paper: do people agree with each other on these codes, and does Claude agree with people as well as people agree with each other?

### The sample: 200 papers, plus 20 for calibration

**160 papers that Claude included** (CORE or PARTIAL), stratified by Claude's primary level:

| Utterance | Interaction | Trajectory | Relationship | Agency | Cross-level |
| --- | --- | --- | --- | --- | --- |
| 40 | 30 | 30 | 25 (or all, if fewer) | 30 | 5 |

Within each level, spread the papers across venues and years. **\[ML\]** Include at least 15 journal papers (JMLR + TMLR) and at least 15 papers coded under R27–R32 or with span = synthetic or model-only, so the new rules and value are tested.

**40 papers that Claude labeled OUT,** taken from the keyword matches. Half are random; half are borderline (confidence medium or low). These measure screening errors. **\[ML\]** Include at least 10 RL or theory papers, the main ML source of borderline cases.

**20 more papers for calibration,** not part of the 200.

### How to annotate

1. **Blind and independent.** Annotators never see Claude's labels or each other's. If people see Claude's answer first, they tend to agree with it, which inflates agreement.
2. **The same information as Claude:** title, abstract, and the same introduction and setup excerpts.
3. **The same codebook:** Sections 4 and 6, frozen. Each annotator gives a screening label; for CORE or PARTIAL papers, also the primary level, primary type, span, topics and tags.
4. **Calibration first.** All five code the 20 calibration papers, meet for an hour on the disagreements, and fix unclear wording (v1 → v1.1). Then freeze the codebook. If it changed, Claude recodes the whole corpus before any comparison.
5. **Tool.** One Google Sheet (or Label Studio project) per annotator, with dropdowns for every field and the papers in a different random order for each person. About four minutes a paper, so roughly 13 hours each, in four sittings.
6. **Optional second pass, after the blind one:** annotators see Claude's labels and mark each as agree or disagree. Report this only as a secondary number.

**\[ML\] Annotators.** Where possible, use the same five people as the NLP-venue study, so agreement is comparable across the two.

### What to compute

For the screening label, level, contribution type and span, and per topic as present or absent (topics with at least 10 positives):

1. **Agreement among people:** Fleiss' kappa across the five annotators, checked with Krippendorff's alpha (which handles papers where some annotators said OUT and gave no level).
2. **Claude against people:** the reference is the human majority (at least 3 of 5); papers with no majority are settled by discussion. Report Cohen's kappa, accuracy, and a confusion matrix for level.
3. **Is Claude as good as a person? (leave-one-out):** each annotator's Cohen's kappa against the majority of the other four, and Claude's kappa against the same four-person majority. Report whether Claude falls inside the human range.
4. **Screening quality:** precision and recall of Claude's IN labels (CORE + PARTIAL) against the human majority.
5. **Intervals:** a 95% bootstrap interval for every kappa (1,000 resamples over papers).

**Reading kappa:** 0.41–0.60 moderate; 0.61–0.80 substantial; above 0.80 almost perfect.

**Target:** at least 0.6 for level, contribution type and span. If a dimension falls short: read its confusion matrix, fix the definition causing the confusion, recode with Claude, and check on a fresh set of 50 papers. Report that you did this.

### The table to report

| Dimension | Fleiss' kappa, 5 people (95% CI) | Claude vs human majority: Cohen's kappa (95% CI) | Individual people vs majority of others: range | Claude accuracy |
| --- | --- | --- | --- | --- |
| Screening label |  |  |  |  |
| Level |  |  |  |  |
| Contribution type |  |  |  |  |
| Span |  |  |  |  |
| Topics (mean of per-topic values) |  |  |  |  |

## 9. Step 5: analyses and figures

Keep to a few clean results that tell a story. Every analysis runs on **CORE papers**; the robustness checks rerun them more widely. The figures are suggestions; the numbers decide what is interesting.

| # | Question | How | Figure |
| --- | --- | --- | --- |
| **A1** | How fast did the field grow? | CORE papers per year, per venue (NeurIPS, ICML, ICLR, journals), as counts and as a share of all accepted papers | Line chart: counts, with the share on a second panel |
| **A2** | Which levels get the attention, and how did that change? | Share of CORE papers at each primary level, per year | 100% stacked bars by year, plus a table of counts |
| **A3** | Attack, defense or evaluation, and at which levels? | (a) Type shares per year; (b) level × type, row-normalized; (c) ratio of attacks to defenses per level | Stacked bars, and a heatmap of level × type |
| **A4** | What do experiments actually test? | Span shares per year; level × span. Key number: the share of trajectory- and relationship-level papers tested on a single prompt. **\[ML\]** Also the share with span = synthetic or model-only | Line of the single-prompt share by year; heatmap of level × span |
| **A5** | Which topics rose and fell? | Topic × year counts; the biggest risers 2023–2026; the first year each topic appears | Heatmap of topic × year |
| **A6** | **\[ML\]** Do venues differ? | (a) Conferences vs journals; (b) NeurIPS vs ICML vs ICLR. Compare level, type and span distributions; report Cramér's V, not only p. Main tracks only, so the D&B/E&D and position tracks don't drive the result | Paired bars |
| **A7** | Where do defenses act? | Mitigation-stage shares among defense papers, per year | Stacked bars |
| **A8** | **\[ML\]** How much is benchmark work? | Share of CORE papers in the D&B/E&D track, and the share of Evaluation-type papers published there vs the main track | Stacked bars by year |

The NLP-vs-ML comparison moves to the merged analysis once both studies are done, using the same codebook fields.

### Statistics

- **Every share** gets a 95% Wilson interval.
- **Trends:** logistic regression of the outcome (for example, "tested on a single prompt") on year, with venue as a covariate. Report the odds ratio per year with its interval.
- **2026 is partial.** Mark it in every figure, and rerun each trend without 2026.

### Robustness checks (one table in the SI)

Rerun A1–A4:

1. with CORE + PARTIAL instead of CORE only;
2. without papers whose topics include factuality and hallucination;
3. **\[ML\]** without the D&B/E&D track;
4. **\[ML\]** without position papers;
5. **\[ML\]** without journals;
6. **\[ML\]** without papers screened in under R28 (alignment theory with no LLM experiments).

Report whether any headline changes direction.

### Figure rules

- One message per figure, and a title that states the finding ("Single-prompt tests still dominate"), not the topic.
- The same five colors for the five levels in every figure, chosen once and shared with the NLP-venue study.
- Counts available behind every share (a table or the Sheet).

### The one-page results summary

Fill each line with a number and its interval, then keep the five to seven strongest:

1. **Growth:** "Conversational safety went from \_\_ papers (\_\_% of all papers) at ML venues in 2020 to \_\_ (\_\_%) in 2026."
2. **Concentration:** "\_\_% of papers address the utterance level; \_\_% the relationship level."
3. **Testing:** "\_\_% test a single prompt, including \_\_% of trajectory- and relationship-level papers."
4. **Balance:** "Attacks outnumber defenses \_\_ to 1 at the \_\_ level."
5. **Agency:** "Agency-level papers rose from \_\_% to \_\_% of the field."
6. **Venues:** "ICLR publishes \_\_ times more agency-level work than journals" (or whatever the data show).
7. **Agreement:** "People agreed with each other at kappa = \_\_; Claude agreed with the human majority at kappa = \_\_, within the human range."

## 10. Deliverables, file formats, roles and timeline

### Files to hand back

| File | Contents |
| --- | --- |
| `data/db/papers.parquet` (+ CSV) | Every paper, with the schema in Section 3 |
| `counts.csv` | Our counts against the official counts, per venue, year and track, with the source of each official number |
| `keywords_v2.txt`, `recall_audit.md` | The prefilter terms; the audit sample, the misses and the recall estimate, overall and per venue |
| `data/db/screening.parquet` | `paper_id`, label, rule, reason, confidence, keyword flag, any human override (with who and why) |
| `data/db/codes.parquet` | All codes for CORE and PARTIAL papers: passes A and B, adjudicated values and the flags |
| `runs/` | Every raw model response, and `LOG.md` (date, model ID, prompt version, counts in and out) |
| `annotation/` | Calibration sheets, the five blind annotation sheets, majority labels, adjudications and `agreement_report.md` with the table from Section 8 |
| `figures/` | A1–A8 as PDF and PNG, with the counts behind each |
| `summary.md` | The one-page results summary (Section 9) |
| `methods_SI.md` | 300–500 words: sources and freeze date, tracks included and excluded, journal deduplication, prefilter and recall, screening and coding (model ID, prompt versions, passes), the human study and its kappa values, the robustness checks |

Also put the screened and coded corpus in a shared Sheet, one tab per stage, so the review authors can browse it.

### Roles (fill in names)

| Role | Does | Who |
| --- | --- | --- |
| Coordinator | Owns the repository, the logs and the decision log; signs off each step |  |
| Database | Step 1 and the count checks |  |
| Screening and coding | Steps 2–3, the recall audit and the A/B passes |  |
| Annotators (5) | Calibration and the blind annotation of the 200 |  |
| Analysis | Step 5, the figures and the summary |  |

The study lead signs off the codebook freeze before the blind annotation starts.

### Timeline (suggested; the study lead to set the dates)

| Week | Work | Done when |
| --- | --- | --- |
| 1 | Database and count checks | `counts.csv` shows no unexplained gaps over 1%; excluded tracks confirmed absent |
| 2 | Prefilter, screening, recall audit | Recall of at least 97%, low-confidence cases resolved |
| 3 | Coding (passes A and B); calibration round | Disagreements adjudicated; codebook frozen |
| 4 | Blind annotation of the 200; agreement | Agreement table filled in |
| 5 | Analyses, figures, summary, methods text | Summary and figures shared |

At the end of each week, post the counts in and out of that step in the channel.

## 11. Quality rules and what not to do

- **Do not code verifiability or the reference type** (answer key / written standard / no fixed reference).
- **Do not sample before Step 4.** Every paper is collected, screened and coded. Only the human agreement study uses a sample.
- **Do not let Claude fill gaps from memory.** No title, abstract, count or code may come from anywhere but the text provided. A missing abstract is recorded as missing.
- **Do not change a prompt or the codebook in the middle of a step.** Make a new version and rerun the step.
- **Do not show Claude's labels to annotators** before the blind pass is finished.
- **Do not hand-edit outputs.** Corrections go in `overrides.csv` with the paper ID, the field, the old and new values, who changed it, and why.
- **Do not mix in the pilot's numbers** (977 evaluations from ACL, EMNLP and NAACL 2024–2026).
- **\[ML\] Do not count a paper twice.** A journal paper presented at a conference is one row, under the journal.
- **Do not report a percentage without its count and denominator.**
- **Check licenses before sharing data publicly.** **\[ML\]** OpenReview, PMLR, JMLR and TMLR content licenses differ by venue and year; record each in `decisions.md`. Publicly, share paper IDs and our codes, not the full abstracts.
- **Keep a decision log** (`decisions.md`). Every judgment call goes in it: a new rule, an edge case, a changed definition, with the date and who made it. When in doubt, ask, then log the answer.

## Sources

Checked on 24 Nov 2026:

- [Introducing the Evaluations & Datasets Track at NeurIPS 2026](https://blog.neurips.cc/2026/03/23/introducing-the-evaluations-datasets-track-at-neurips-2026/)
- [NeurIPS 2025 Position Paper Track](https://blog.neurips.cc/2025/04/01/neurips-2025-position-paper-track/)
- [Announcing the NeurIPS 2026 Journal Track](https://blog.neurips.cc/2026/10/15/announcing-the-neurips-2026-journal-track/)
- [PMLR Volume 306 (ICML 2026)](https://proceedings.mlr.press/v306/)
- [A Retrospective on the ICLR 2026 Review Process](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the)
- [ICLR 2026 Fact Sheet](https://media.iclr.cc/Conferences/ICLR2026/ICLR2026_Fact_Sheet.pdf)

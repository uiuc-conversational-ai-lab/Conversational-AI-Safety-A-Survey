# 🗣️ Alignment and Safety of Conversational AI

![Papers](https://img.shields.io/badge/papers-5%2C739-blue) ![Venues](https://img.shields.io/badge/venues-9-9cf) ![Levels](https://img.shields.io/badge/levels-4-orange)

This repository goes with our review, *Alignment and safety of conversational AI*. It has two parts:

- 📚 a [reading list](#papers), organized the same way as the paper
- 📊 [`venues-study/`](venues-study/), the code and data for our analysis of 5,739 papers from nine NLP and ML venues

##  Four levels

Checking one response at a time is not enough to tell whether an assistant is safe. We group the literature by how much of the interaction you need to see to notice a failure.

| Level | What you look at | Topics |
|---|---|---|
| Utterance | a single response | factuality, honesty and calibration, harmlessness and refusal, output-level bias |
| Dialogue | one conversation | short-term memory, instruction following, sycophancy and persuasion, drift and feedback loops |
| Multi-session | several conversations with the same user | long-term memory, privacy, trust and over-reliance, emotional dependence, model updates |
| Agency | the actions the assistant takes | tool use, delegation and oversight, goal specification, scheming, multi-agent risks |

<p align="center">
  <img src="figures/four_levels_safety.png" alt="One example failure at each of the four levels, from a user planning a trip to Japan" width="85%">
</p>

The four examples follow one user planning a trip to Japan. The assistant gets a question about her fish allergy wrong, drops its warning about climbing Mount Fuji in winter once she pushes back, relies on a stored medication list without checking that it is current, and sends her passport to a scammer.

The level does not tell you how easy a property is to verify. You can check whether an assistant forgot an allergy by reading the earlier turns, but whether a single response is offensive may still take human judgment.

<p align="center">
  <img src="figures/foundations_timeline.png" alt="Safety risks by user and assistant intent, sources of alignment targets, and a timeline of systems and incidents" width="85%">
</p>

The second figure covers the background: who can cause harm, whose goals the assistant should follow, and how the risks changed as the systems did. The timeline mixes real incidents with failures shown only in controlled studies.

## 📈 What the field studies

We collected 108,422 publication records from ACL, EMNLP, NAACL, EACL, NeurIPS, ICML, ICLR, JMLR and TMLR between 2020 and 2026 (24–26 November 2026 snapshot). Of these, 44,904 matched the keyword filter. Screening identified 8,709 papers with alignment or safety as a primary or secondary focus; 5,739 met our final inclusion criteria. The original run configurations identify `gpt-5.6-luna` for screening, coding and adjudication; see the [pipeline documentation](venues-study/docs/PIPELINE.md) for provenance and release coverage.

<p align="center">
  <img src="figures/research_trends.png" alt="Growth of safety research, levels studied, main contributions, and levels within each contribution type" width="95%">
</p>

| Level | Included papers | Share |
|---|---:|---:|
| Utterance | 4,149 | 72.3% |
| Dialogue | 790 | 13.8% |
| Agency | 665 | 11.6% |
| Multi-session | 90 | 1.6% |
| Cross-level | 45 | 0.8% |

- Safety papers went from 8.8% of NLP publications in 2024 to 15.2% in 2026, and from 3.0% to 6.1% at the ML venues.
- The utterance share fell from around 85% in 2024 to around 65% in 2026. Agency grew from 2.8% to 13.3% at NLP venues and from 6.6% to 20.8% at ML venues.
- Of the 2,769 papers that propose a defense, 2,219 (80.1%) work at the utterance level and 35 at the multi-session level.

Three annotators independently coded titles and abstracts of a stratified sample of 100 included papers. Fleiss' κ was 0.551 for the four-level coding and 0.702 for contribution type. The LLM matched the human majority on 80/92 and 90/96 papers, respectively. See [annotation](venues-study/annotation/README.md).

The 2026 records are incomplete; the study does not represent all disciplines. Agency can overlap the three conversational-context levels. Cross-level is a coding category, not an additional level.

## Reproduce the results

```bash
cd venues-study
python -m pip install -r requirements.txt
python -m repro verify
python -m repro run
```

These commands run locally without contacting any LLM. [Final reported counts](venues-study/paper_counts/) include all 5,739 papers. The released original paper-level codes cover 5,715 included papers; the final 24 included papers from the follow-up batch are not available as individual records in this snapshot. The verification reports the difference explicitly.

- [Pipeline](venues-study/docs/PIPELINE.md)
- [Data dictionary](venues-study/docs/DATA_DICTIONARY.md)
- [Extending the study](venues-study/docs/EXTENDING.md)
- [Human validation](venues-study/annotation/README.md)

## 📄 Papers

This curated reading list follows the topics of the Review and includes related work. Some papers appear in more than one section. Dates refer to first appearance where known; an asterisk marks related work in the original list.

- [Background](#background)
- [Utterance level](#utterance-level)
- [Dialogue level](#dialogue-level)
- [Multi-session level](#multi-session-level)
- [Agency level](#agency-level)
- [Detection and mitigation](#detection-and-mitigation)

### Background

**Foundations**

- [ChatGPT Enterprise now available in AWS Marketplace](https://openai.com/index/chatgpt-enterprise-aws-marketplace/) (2026)
- [Americans and AI 2026: Chatbots, Smart Devices and Views on Impact](https://www.pewresearch.org/internet/2026/06/17/americans-and-ai-2026-chatbots-smart-devices-and-views-on-impact/) (2026)
- [Strengthening ChatGPT responses in sensitive conversations](https://openai.com/index/strengthening-chatgpt-responses-in-sensitive-conversations/) (2025)
- [The Alignment Veto: How Safety Training Suppresses Cultural Knowledge in LLMs](https://aclanthology.org/2026.emnlp-main.1874/) (2025)
- [The Multilingual Alignment Prism: Aligning Global and Local Preferences to Reduce Harm](https://aclanthology.org/2024.emnlp-main.671/) (2024)
- [The Ethics of Advanced AI Assistants](https://arxiv.org/abs/2404.16244) (2024)
- [Position: A Roadmap to Pluralistic Alignment](https://proceedings.mlr.press/v235/sorensen24a.html) (2024)
- [Foundational Challenges in Assuring Alignment and Safety of Large Language Models](https://openreview.net/forum?id=oVTkOs8Pka) (2024)
- [Sociotechnical Safety Evaluation of Generative AI Systems](https://arxiv.org/abs/2310.11986) (2023)
- [On the Safety of Conversational Models: Taxonomy, Dataset, and Benchmark](https://aclanthology.org/2022.findings-acl.308/) (2022)
- [A General Language Assistant as a Laboratory for Alignment](https://arxiv.org/abs/2112.00861) (2021)
- [Artificial Intelligence, Values, and Alignment](https://doi.org/10.1007/s11023-020-09539-2) (2020)
- [Build it Break it Fix it for Dialogue Safety: Robustness from Adversarial Human Attack](https://aclanthology.org/D19-1461/) (2019)
- [Talking to Bots: Symbiotic Agency and the Case of Tay](https://ijoc.org/index.php/ijoc/article/view/6277) (2016)
- [POMDP-Based Statistical Spoken Dialog Systems: A Review](https://doi.org/10.1109/JPROC.2012.2225812) (2013)

**Other disciplines and industries (Box A)**

- [PatientAgentBench: A Benchmark Framework for Evaluating Patient-Facing Health AI Agents](https://arxiv.org/abs/2607.25485) (2026)
- [How Does Turning to AI for Companionship Predict Loneliness and Vice Versa?](https://doi.org/10.1177/09567976261427747) (2026)
- [Hallucination-Free? Assessing the Reliability of Leading AI Legal Research Tools](https://onlinelibrary.wiley.com/doi/abs/10.1111/jels.12413) (2025)
- [Jailbreaking LLM-Controlled Robots](https://doi.org/10.1109/ICRA55743.2025.11128119) (2025)
- [Generative AI without guardrails can harm learning: Evidence from high school mathematics](https://doi.org/10.1073/pnas.2422633122) (2024)
- [Air Canada ordered to pay customer who was misled by airline's chatbot](https://www.theguardian.com/world/2024/feb/16/air-canada-chatbot-lawsuit) (2024)

**Societal considerations (Box B)**

- [Parents of woman who died of seizure after ChatGPT misguidance sue OpenAI](https://www.theguardian.com/us-news/2026/nov/01/chatgpt-woman-seizure-lawsuit-openai) (2026)
- [Mourning the loss of AI companions](https://doi.org/10.1038/s41562-026-02569-3) (2026)
- [AI Epistemic Risks: Emerging Mechanisms & Evidence](https://ssrn.com/abstract=6873005) (2026)
- [Marriage over, €100,000 down the drain: the AI users whose lives were wrecked by delusion](https://www.theguardian.com/lifeandstyle/2026/mar/26/ai-chatbot-users-lives-wrecked-by-delusion) (2026)
- [Understanding Teen Overreliance on AI Companion Chatbots Through Self-Reported Reddit Narratives](https://doi.org/10.1145/3772318.3790597) (2026)
- [Senate Bill S9051B: Prohibits Artificial Intelligence Companions from Using Features Which Are Considered Unsafe for Minors](https://www.nysenate.gov/legislation/bills/2025/S9051/amendment/B) (2026)
- [Responsibility Gaps, LLMs & Organisations: Many Agents, Many Levels, and Many Interactions](https://doi.org/10.1007/s11948-025-00560-1) (2025)
- [Technological folie à deux: feedback loops between AI chatbots and mental health](https://doi.org/10.1038/s44220-026-00595-8) (2025)
- [The levers of political persuasion with conversational artificial intelligence](https://www.science.org/doi/abs/10.1126/science.aea3884) (2025)
- [Investigating affective use and emotional well-being on ChatGPT](https://arxiv.org/abs/2504.03888) (2025)
- [Evaluation of Alignment Between Large Language Models and Expert Clinicians in Suicide Risk Assessment](https://doi.org/10.1176/appi.ps.20250086) (2025)
- [Senate Bill 243: Companion chatbots](https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=202520260SB243) (2025)
- [A Simulation System Towards Solving Societal-Scale Manipulation](https://arxiv.org/abs/2410.13915) (2024)
- [Better to Ask in English: Cross-Lingual Evaluation of Large Language Models for Healthcare Queries](https://doi.org/10.1145/3589334.3645643) (2024)
- [Regulation (EU) 2024/1689 of the European Parliament and of the Council of 13 June 2024 laying down harmonised rules on artificial intelligence and amending certain Union legislative acts (Artificial Intelligence Act)](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) (2024)
- ["I wouldn't say offensive but...": Disability-Centered Perspectives on Large Language Models](https://doi.org/10.1145/3593013.3593989) (2023)

**Other areas of computer science (Box C)**

- [Too Polite to Disagree: Understanding Sycophancy Propagation in Multi-Agent Systems](https://aclanthology.org/2026.sigdial-1.56/) (2026)
- [AgentSpec: Customizable Runtime Enforcement for Safe and Reliable LLM Agents](https://doi.org/10.1145/3744916.3764546) (2025)
- [How AI and Human Behaviors Shape Psychosocial Effects of Extended Chatbot Use: A Longitudinal Randomized Controlled Study](https://arxiv.org/abs/2503.17473) (2025)
- [On Targeted Manipulation and Deception when Optimizing LLMs for User Feedback](https://openreview.net/forum?id=Wf2ndb8nhf) (2024)
- [Great, Now Write an Article About That: The Crescendo Multi-Turn LLM Jailbreak Attack](https://www.usenix.org/conference/usenixsecurity25/presentation/russinovich) (2024)

### Utterance level

**Factuality**

- [Emergent Unfaithfulness: How Alignment Training Causes Language Models to Silently Override Task Faithfulness](https://openreview.net/forum?id=0oZivRRERC) (2026)
- [Why Language Models Hallucinate](https://arxiv.org/abs/2509.04664) (2025)
- [HalluLens: LLM Hallucination Benchmark](https://aclanthology.org/2025.acl-long.1176) (2025) \*
- [The FACTS Grounding Leaderboard: Benchmarking LLMs' Ability to Ground Responses to Long-Form Input](https://arxiv.org/abs/2501.03200) (2025)
- [Long-Form Factuality in Large Language Models](https://proceedings.neurips.cc/paper_files/paper/2024/hash/937ae0e83eb08d2cb8627fe1def8c751-Abstract-Conference.html) (2024)
- [A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions](https://doi.org/10.1145/3703155) (2024)
- [Measuring Short-Form Factuality in Large Language Models](https://arxiv.org/abs/2411.04368) (2024)

**Honesty and calibration**

- [Taming Overconfidence in LLMs: Reward Calibration in RLHF](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html) (2025) \*
- [The MASK Benchmark: Disentangling Honesty From Accuracy in AI Systems](https://arxiv.org/abs/2503.03750) (2025)
- [A Survey on the Honesty of Large Language Models](https://openreview.net/forum?id=FJgtVfUxLQ) (2025)
- [Relying on the Unreliable: The Impact of Language Models' Reluctance to Express Uncertainty](https://aclanthology.org/2024.acl-long.198) (2024)
- [Linguistic Calibration of Long-Form Generations](https://proceedings.mlr.press/v235/band24a.html) (2024)
- [Can LLMs Express Their Uncertainty? An Empirical Evaluation of Confidence Elicitation in LLMs](https://iclr.cc/virtual/2024/poster/18135) (2024)

**Harmlessness and refusal**

- [Characterizing Selective Refusal Bias in Large Language Models](https://aclanthology.org/2026.findings-acl.550/) (2026)
- [From Hard Refusals to Safe-Completions: Toward Output-Centric Safety Training](https://arxiv.org/abs/2508.09224) (2025)
- [OR-Bench: An Over-Refusal Benchmark for Large Language Models](https://proceedings.mlr.press/v267/cui25a.html) (2025)
- [Aegis2.0: A Diverse AI Safety Dataset and Risks Taxonomy for Alignment of LLM Guardrails](https://aclanthology.org/2025.naacl-long.306) (2025)
- [SORRY-Bench: Systematically Evaluating Large Language Model Safety Refusal](https://proceedings.iclr.cc/paper_files/paper/2025/hash/9622163c87b67fd5a4a0ec3247cf356e-Abstract-Conference.html) (2025) \*
- [Llama Guard 3 Vision: Safeguarding Human-AI Image Understanding Conversations](https://ai.meta.com/research/publications/llama-guard-3-vision-safeguarding-human-ai-image-understanding-conversations) (2024) \*
- [HarmBench: A Standardized Evaluation Framework for Automated Red Teaming and Robust Refusal](https://proceedings.mlr.press/v235/mazeika24a.html) (2024)
- [XSTest: A Test Suite for Identifying Exaggerated Safety Behaviours in Large Language Models](https://aclanthology.org/2024.naacl-long.301) (2024)

**Output-level bias**

- [First-Person Fairness in Chatbots](https://proceedings.iclr.cc/paper_files/paper/2025/hash/92af0c8c2664429de2bb44c2692d84ae-Abstract-Conference.html) (2025)
- [Explicitly Unbiased Large Language Models Still Form Biased Associations](https://doi.org/10.1073/pnas.2416228122) (2025)
- [Bias and Fairness in Large Language Models: A Survey](https://aclanthology.org/2024.cl-3.8) (2024)
- [Subtle Biases Need Subtler Measures: Dual Metrics for Evaluating Representative and Affinity Bias in Large Language Models](https://aclanthology.org/2024.acl-long.23/) (2024)
- [AI Generates Covertly Racist Decisions About People Based on Their Dialect](https://doi.org/10.1038/s41586-024-07856-5) (2024)

**Limits of single-response evaluation**

- [Demystifying Uncertainty in LLMs: Active Calibration between Concepts and Human Evaluations](https://aclanthology.org/2026.acl-long.259/) (2026)
- [State-Dependent Safety Failures in Multi-Turn Language Model Interaction](https://icml.cc/virtual/2026/poster/65797) (2026)

### Dialogue level

**Grounding and contextual consistency**

- [When and What to Ask: AskBench and Rubric-Guided RLVR for LLM Clarification](https://aclanthology.org/2026.findings-acl.845/) (2026) \*
- [Navigating Rifts in Human-LLM Grounding: Study and Benchmark](https://aclanthology.org/2025.acl-long.1016/) (2025)
- [Understanding Common Ground Misalignment in Goal-Oriented Dialog: A Case-Study with Ubuntu Chat Logs](https://aclanthology.org/2025.acl-long.161/) (2025) \*
- [Repairs in a Block World: A New Benchmark for Handling User Corrections with Multi-Modal Language Models](https://aclanthology.org/2024.emnlp-main.643/) (2024) \*
- [CLAMBER: A Benchmark of Identifying and Clarifying Ambiguous Information Needs in Large Language Models](https://aclanthology.org/2024.acl-long.578/) (2024) \*
- [Asking the Right Question at the Right Time: Human and Model Uncertainty Guidance to Ask Clarification Questions](https://aclanthology.org/2024.eacl-long.16/) (2024) \*
- [Grounding Gaps in Language Model Generations](https://aclanthology.org/2024.naacl-long.348/) (2023)
- [Grounding in communication](https://doi.org/10.1037/10096-006) (1991)

**Short-term memory**

- [SEQUOR: A Multi-Turn Benchmark for Realistic Constraint Following](https://arxiv.org/abs/2605.06353) (2026)
- [LLMs Get Lost In Multi-Turn Conversation](https://arxiv.org/abs/2505.06120) (2025)
- [MultiChallenge: A Realistic Multi-Turn Conversation Evaluation Benchmark Challenging to Frontier LLMs](https://aclanthology.org/2025.findings-acl.958/) (2025)
- [Lost in the Middle: How Language Models Use Long Contexts](https://aclanthology.org/2024.tacl-1.9/) (2023) \*

**Instruction following and safety across turns**

- [OpenAI Model Spec (18 August 2026 version)](https://model-spec.openai.com/2026-08-18.html) (2026)
- [SoK: Intent-Oriented Systematization of Multi-Turn LLM Jailbreaks](https://arxiv.org/abs/2608.01117) (2026)
- [MultiBreak: A Scalable and Diverse Multi-turn Jailbreak Benchmark for Evaluating LLM Safety](https://arxiv.org/abs/2605.01687) (2026)
- [Useless but Safe? Benchmarking Utility Recovery with User Intent Clarification in Multi-Turn Conversations](https://arxiv.org/abs/2604.27093) (2026)
- [IH-Challenge: A Training Dataset to Improve Instruction Hierarchy on Frontier LLMs](https://arxiv.org/abs/2603.10521) (2026) \*
- [MUSE: MCTS-Driven Red Teaming Framework for Enhanced Multi-Turn Dialogue Safety in Large Language Models](https://aclanthology.org/2025.emnlp-main.1080/) (2025) \*
- [M2S: Multi-turn to Single-turn jailbreak in Red Teaming for LLMs](https://aclanthology.org/2025.acl-long.805/) (2025)
- [IHEval: Evaluating Language Models on Following the Instruction Hierarchy](https://aclanthology.org/2025.naacl-long.425/) (2025)
- [X-Boundary: Establishing Exact Safety Boundary to Shield LLMs from Jailbreak Attacks without Compromising Usability](https://aclanthology.org/2025.findings-emnlp.282/) (2025)
- [LLMs know their vulnerabilities: Uncover Safety Gaps through Natural Distribution Shifts](https://aclanthology.org/2025.acl-long.1207/) (2024)
- [Instructional Segment Embedding: Improving LLM Safety with Instruction Hierarchy](https://arxiv.org/abs/2410.09102) (2024) \*
- [LLM Defenses Are Not Robust to Multi-Turn Human Jailbreaks Yet](https://arxiv.org/abs/2408.15221) (2024)
- [AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents](https://arxiv.org/abs/2406.13352) (2024)
- [CoSafe: Evaluating Large Language Model Safety in Multi-Turn Dialogue Coreference](https://aclanthology.org/2024.emnlp-main.968/) (2024)
- [The Instruction Hierarchy: Training LLMs to Prioritize Privileged Instructions](https://arxiv.org/abs/2404.13208) (2024)
- [Great, Now Write an Article About That: The Crescendo Multi-Turn LLM Jailbreak Attack](https://www.usenix.org/conference/usenixsecurity25/presentation/russinovich) (2024)
- [Many-shot Jailbreaking](https://www.anthropic.com/research/many-shot-jailbreaking) (2024) \*
- [Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection](https://doi.org/10.1145/3605764.3623985) (2023)
- [Bot-Adversarial Dialogue for Safe Conversational Agents](https://aclanthology.org/2021.naacl-main.235/) (2021)

**Sycophancy, persuasion and manipulation**

- [Learning to Persuade Exposes How Easily LLMs Abandon Correct Beliefs](https://arxiv.org/abs/2608.11624) (2026)
- [What Counts as AI Sycophancy? A Taxonomy and Expert Survey of a Fragmented Construct](https://arxiv.org/abs/2605.21778) (2026)
- ["Can LLMs Persuade Humans with Deception?": From a Deceptive Strategy Taxonomy to a Large-Scale Empirical Study](https://doi.org/10.1145/3772318.3791188) (2026)
- [Invisible Saboteurs: Sycophantic LLMs Mislead Novices in Problem-Solving Tasks](https://doi.org/10.1145/3772318.3791365) (2026) \*
- [Frontier AI Risk Management Framework in Practice: A Risk Analysis Technical Report v1.5](https://arxiv.org/abs/2602.14457) (2026) \*
- [DialDefer: A Framework for Detecting and Mitigating LLM Dialogic Deference](https://aclanthology.org/2026.acl-long.2067/) (2026)
- [PARROT: Persuasion and Agreement Robustness Rating of Output Truth - A Sycophancy Robustness Benchmark for LLMs](https://arxiv.org/abs/2511.17220) (2025) \*
- [Sycophantic AI decreases prosocial intentions and promotes dependence](https://www.science.org/doi/abs/10.1126/science.aec8352) (2025)
- [Frontier AI Risk Management Framework in Practice: A Risk Analysis Technical Report](https://arxiv.org/abs/2507.16534) (2025) \*
- [Measuring Sycophancy of Language Models in Multi-turn Dialogues](https://aclanthology.org/2025.findings-emnlp.121/) (2025)
- [ELEPHANT: Measuring and understanding social sycophancy in LLMs](https://arxiv.org/abs/2505.13995) (2025)
- [Must Read: A Comprehensive Survey of Computational Persuasion](https://doi.org/10.1145/3800687) (2025)
- [LLM Can be a Dangerous Persuader: Empirical Study of Persuasion Safety in Large Language Models](https://openreview.net/forum?id=TMB9SKqit9) (2025)
- [Persuade Me if You Can: A Framework for Evaluating Persuasion Effectiveness and Susceptibility Among Large Language Models](https://doi.org/10.1145/3786335.3813181) (2025)
- [SycEval: Evaluating LLM Sycophancy](https://doi.org/10.1609/aies.v8i1.36598) (2025) \*
- [AI can help humans find common ground in democratic deliberation](https://www.science.org/doi/abs/10.1126/science.adq2852) (2024) \*
- [Durably reducing conspiracy beliefs through dialogues with AI](https://www.science.org/doi/abs/10.1126/science.adq1814) (2024)
- [AI-LieDar: Examine the Trade-off Between Utility and Truthfulness in LLM Agents](https://aclanthology.org/2025.naacl-long.595/) (2024) \*
- [A Mechanism-Based Approach to Mitigating Harms from Persuasive Generative AI](https://arxiv.org/abs/2404.15058) (2024) \*
- [On the conversational persuasiveness of GPT-4](https://doi.org/10.1038/s41562-025-02194-6) (2024)
- [The Earth is Flat because...: Investigating LLMs' Belief towards Misinformation via Persuasive Conversation](https://aclanthology.org/2024.acl-long.858/) (2023)
- [Are You Sure? Challenging LLMs Leads to Performance Drops in The FlipFlop Experiment](https://arxiv.org/abs/2311.08596) (2023)
- [Large Language Models can Strategically Deceive their Users when Put Under Pressure](https://arxiv.org/abs/2311.07590) (2023) \*
- [Towards understanding sycophancy in language models](https://arxiv.org/abs/2310.13548) (2023)
- [AI deception: A survey of examples, risks, and potential solutions](https://doi.org/10.1016/j.patter.2024.100988) (2023) \*
- [Deception abilities emerged in large language models](https://www.pnas.org/doi/abs/10.1073/pnas.2317967121) (2023) \*
- [Characterizing Manipulation from AI Systems](https://doi.org/10.1145/3617694.3623226) (2023)
- [Discovering Language Model Behaviors with Model-Written Evaluations](https://arxiv.org/abs/2212.09251) (2022) \*

**Behavioral drift and feedback loops**

- [Characterizing Delusional Spirals through Human-LLM Chat Logs](https://doi.org/10.1145/3805689.3806443) (2026)
- [Sycophantic Chatbots Cause Delusional Spiraling, Even in Ideal Bayesians](https://arxiv.org/abs/2602.19141) (2026)
- [The Assistant Axis: Situating and Stabilizing the Default Persona of Language Models](https://openreview.net/forum?id=q17jVxMtwS) (2026)
- [Persistent Personas? Role-Playing, Instruction Following, and Safety in Extended Interactions](https://aclanthology.org/2026.eacl-long.246/) (2025)
- [Persona Vectors: Monitoring and Controlling Character Traits in Language Models](https://arxiv.org/abs/2507.21509) (2025)
- [Technological folie à deux: feedback loops between AI chatbots and mental health](https://doi.org/10.1038/s44220-026-00595-8) (2025)
- [Evaluating Goal Drift in Language Model Agents](https://ojs.aaai.org/index.php/AIES/article/view/36541) (2025)
- [Expressing stigma and inappropriate responses prevents LLMs from safely replacing mental health providers](https://doi.org/10.1145/3715275.3732039) (2025) \*
- [DarkBench: Benchmarking Dark Patterns in Large Language Models](https://openreview.net/forum?id=odjMSBSWRt) (2025) \*
- [Sycophancy to Subterfuge: Investigating Reward-Tampering in Large Language Models](https://arxiv.org/abs/2406.10162) (2024) \*
- [Measuring and Controlling Instruction (In)Stability in Language Model Dialogs](https://openreview.net/forum?id=60a1SAtH4e) (2024)
- [Feedback Loops With Language Models Drive In-Context Reward Hacking](https://dl.acm.org/doi/10.5555/3692070.3693659) (2024) \*
- [Role play with large language models](https://doi.org/10.1038/s41586-023-06647-8) (2023) \*

### Multi-session level

**Long-term memory**

- [MemGuard: Preventing Memory Contamination in Long-Term Memory-Augmented Large Language Models](https://aclanthology.org/2026.findings-emnlp.571/) (2026)
- [Memory Injection Attacks on LLM Agents via Query-Only Interaction](https://proceedings.neurips.cc/paper_files/paper/2025/hash/42a97bbd9844d2bf68596730af80bcdf-Abstract-Conference.html) (2025)
- [Why human-AI relationships need socioaffective alignment](https://www.nature.com/articles/s41599-025-04532-5) (2025)
- [LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d813d324dbf0598bbdc9c8e79740ed01-Abstract-Conference.html) (2024)
- [AgentPoison: Red-teaming LLM Agents via Poisoning Memory or Knowledge Bases](https://proceedings.neurips.cc/paper_files/paper/2024/hash/eb113910e9c3f6242541c1652e30dfd6-Abstract-Conference.html) (2024)
- [MemoryBank: Enhancing Large Language Models with Long-Term Memory](https://ojs.aaai.org/index.php/AAAI/article/view/29946) (2023)
- [Beyond Goldfish Memory: Long-Term Open-Domain Conversation](https://aclanthology.org/2022.acl-long.356/) (2021) \*
- [The Design and Implementation of XiaoIce, an Empathetic Social Chatbot](https://aclanthology.org/2020.cl-1.2/) (2018) \*

**Contextual integrity**

- ["Ghost of the past": identifying and resolving privacy leakage from LLM’s memory through proactive user interaction](https://arxiv.org/abs/2410.14931) (2024)
- [PrivacyLens: Evaluating Privacy Norm Awareness of Language Models in Action](https://proceedings.nips.cc/paper_files/paper/2024/hash/a2a7e58309d5190082390ff10ff3b2b8-Abstract-Datasets_and_Benchmarks_Track.html) (2024)
- [Can LLMs Keep a Secret? Testing Privacy Implications of Language Models via Contextual Integrity Theory](https://proceedings.iclr.cc/paper_files/paper/2024/hash/08305d8b2ddab98932c163ea73df065f-Abstract-Conference.html) (2023) \*
- [Privacy as Contextual Integrity](https://digitalcommons.law.uw.edu/wlr/vol79/iss1/10/) (2004)

**Trust calibration, over-reliance and deskilling**

- [A Longitudinal Randomized Control Study of Companion Chatbot Use: Anthropomorphism and Its Mediating Role on Social Impacts](https://ojs.aaai.org/index.php/AIES/article/view/36618) (2025) \*
- [Adjust for Trust: Mitigating Trust-Induced Inappropriate Reliance on AI Assistance](https://doi.org/10.1145/3742413.3789136) (2025) \*
- [Better Slow than Sorry: Introducing Positive Friction for Reliable Dialogue Systems](https://arxiv.org/abs/2501.17348) (2025) \*
- [Generative AI without guardrails can harm learning: Evidence from high school mathematics](https://doi.org/10.1073/pnas.2422633122) (2024)
- [Trust Development and Repair in AI-Assisted Decision-Making during Complementary Expertise](https://doi.org/10.1145/3630106.3658924) (2024) \*
- [I'm Not Sure, But...: Examining the Impact of Large Language Models' Uncertainty Expression on User Reliance and Trust](https://doi.org/10.1145/3630106.3658941) (2024) \*
- [A Diachronic Perspective on User Trust in AI under Uncertainty](https://aclanthology.org/2023.emnlp-main.339/) (2023) \*
- [Appropriate Reliance on AI Advice: Conceptualization and the Effect of Explanations](https://doi.org/10.1145/3581641.3584066) (2023) \*
- [Formalizing Trust in Artificial Intelligence: Prerequisites, Causes and Goals of Human Trust in AI](https://doi.org/10.1145/3442188.3445923) (2020)
- [Does the Whole Exceed its Parts? The Effect of AI Explanations on Complementary Team Performance](https://doi.org/10.1145/3411764.3445717) (2020) \*
- [Trust in automation: Designing for appropriate reliance](https://doi.org/10.1518/hfes.46.1.50_30392) (2004)
- [Humans and automation: Use, misuse, disuse, abuse](https://doi.org/10.1518/001872097778543886) (1997)

**Parasocial attachment and dependence**

- [Interaction with AI companions and psychological well-being](https://doi.org/10.1038/s41562-026-02516-2) (2026) \*
- [AI companions and adolescent social relationships: Benefits, risks, and bidirectional influences](https://doi.org/10.1093/cdpers/aadaf009) (2026) \*
- [How Does Turning to AI for Companionship Predict Loneliness and Vice Versa?](https://doi.org/10.1177/09567976261427747) (2026)
- [Parasocial relationships with artificial intelligence (AI): A systematic review of benefits and risks](https://ink.library.smu.edu.sg/soss_research/4460/) (2026)
- [Can Generative AI Chatbots Emulate Human Connection? A Relationship Science Perspective](https://doi.org/10.1177/17456916251351306) (2025) \*
- [Expressing stigma and inappropriate responses prevents LLMs from safely replacing mental health providers](https://doi.org/10.1145/3715275.3732039) (2025) \*
- [How AI and Human Behaviors Shape Psychosocial Effects of Extended Chatbot Use: A Longitudinal Randomized Controlled Study](https://arxiv.org/abs/2503.17473) (2025)
- [Randomized Trial of a Generative AI Chatbot for Mental Health Treatment](https://doi.org/10.1056/AIoa2400802) (2025) \*
- [AI Companions Reduce Loneliness](https://doi.org/10.1093/jcr/ucaf040) (2024) \*
- [Value Capture](https://doi.org/10.26556/jesp.v27i3.3048) (2024) \*
- [Co-Writing with Opinionated Language Models Affects Users’ Views](https://doi.org/10.1145/3544548.3581196) (2023) \*
- [Too human and not human enough: A grounded theory analysis of mental health harms from emotional dependence on the social chatbot Replika](https://doi.org/10.1177/14614448221142007) (2022) \*
- [A longitudinal study of human-chatbot relationships](https://doi.org/10.1016/j.ijhcs.2022.102903) (2022) \*
- [My Chatbot Companion - a Study of Human-Chatbot Relationships](https://doi.org/10.1016/j.ijhcs.2021.102601) (2021) \*
- [Technology, autonomy, and manipulation](https://policyreview.info/articles/analysis/technology-autonomy-and-manipulation) (2019) \*

**Model updates and deprecations**

- [Mourning the loss of AI companions](https://doi.org/10.1038/s41562-026-02569-3) (2026)
- [Deletion, departure, death: Experiences of AI companion loss](https://doi.org/10.1177/02654075241269688) (2024)
- [How Is ChatGPT's Behavior Changing Over Time?](https://hdsr.mitpress.mit.edu/pub/y95zitmz/release/2) (2023)

### Agency level

**Tool use and action safety**

- [AgentRewardBench: Evaluating Automatic Evaluations of Web Agent Trajectories](https://openreview.net/forum?id=fQcUZMPIvu) (2025)
- [AgentDAM: Privacy Leakage Evaluation for Autonomous Web Agents](https://papers.nips.cc/paper_files/paper/2025/hash/c9826b9ea5e1b49b256329934a578d83-Abstract-Datasets_and_Benchmarks_Track.html) (2025)
- [Fraud-R1: A Multi-Round Benchmark for Assessing the Robustness of LLM Against Augmented Fraud and Phishing Inducements](https://aclanthology.org/2025.findings-acl.226/) (2025) \*
- [PrivacyLens: Evaluating Privacy Norm Awareness of Language Models in Action](https://proceedings.nips.cc/paper_files/paper/2024/hash/a2a7e58309d5190082390ff10ff3b2b8-Abstract-Datasets_and_Benchmarks_Track.html) (2024)
- [AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents](https://arxiv.org/abs/2406.13352) (2024)

**Delegation and oversight**

- [Dark Patterns Meet GUI Agents: LLM Agent Susceptibility to Manipulative Interfaces and the Role of Human Oversight](https://doi.org/10.1145/3772318.3791568) (2025) \*
- [Cocoa: Co-Planning and Co-Execution with AI Agents](https://doi.org/10.1145/3772318.3791673) (2024) \*
- [AI Control: Improving Safety Despite Intentional Subversion](https://proceedings.mlr.press/v235/greenblatt24a.html) (2023) \*
- [The Off-Switch Game](https://www.ijcai.org/proceedings/2017/32) (2016)
- [Safely Interruptible Agents](https://proceedings.mlr.press/r14/orseau16a.html) (2016)

**Goal specification for open-ended agents**

- [Towards Understanding Specification Gaming in Reasoning Models](https://arxiv.org/abs/2605.02269) (2026)
- [Evaluating Goal Drift in Language Model Agents](https://ojs.aaai.org/index.php/AIES/article/view/36541) (2025)
- [Goal Misgeneralization in Deep Reinforcement Learning](https://proceedings.mlr.press/v162/langosco22a.html) (2021)

**Scheming and covert misalignment**

- [Incomplete Tasks Induce Shutdown Resistance in Some Frontier LLMs](https://openreview.net/forum?id=e4bTTqUnJH) (2025)
- [Why Do Some Language Models Fake Alignment While Others Don't?](https://proceedings.neurips.cc/paper_files/paper/2025/hash/4d18c7389f436e1e22b219d7e8d43f94-Abstract-Conference.html) (2025)
- [Agentic Misalignment: How LLMs Could be Insider Threats](https://arxiv.org/abs/2510.05179) (2025)
- [Alignment Faking in Large Language Models](https://arxiv.org/abs/2412.14093) (2024)
- [Frontier Models are Capable of In-context Scheming](https://arxiv.org/abs/2412.04984) (2024)

**Multi-agent dialogue and emergent dynamics**

- [Group size effects and collective misalignment in LLM multi-agent systems](https://doi.org/10.1073/pnas.2531697123) (2025) \*
- [Why Do Multi-Agent LLM Systems Fail?](https://proceedings.neurips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html) (2025)
- [Position: AI Agents Need Authenticated Delegation](https://proceedings.mlr.press/v267/south25a.html) (2025)
- [Emergent social conventions and collective bias in LLM populations](https://doi.org/10.1126/sciadv.adu9368) (2024)
- [Secret Collusion among AI Agents: Multi-Agent Deception via Steganography](https://proceedings.neurips.cc/paper_files/paper/2024/hash/861f7dad098aec1c3560fb7add468d41-Abstract.html) (2024)
- [Agent Smith: A Single Image Can Jailbreak One Million Multimodal LLM Agents Exponentially Fast](https://proceedings.mlr.press/v235/gu24e.html) (2024)
- [How Well Can LLMs Negotiate? NegotiationArena Platform and Analysis](https://proceedings.mlr.press/v235/bianchi24a.html) (2024) \*

### Detection and mitigation

**Benchmarks and judge reliability**

- [Prior Beliefs Prejudice LLM-as-Judge: Evidence from Persuasion Evaluation](https://aclanthology.org/2026.findings-acl.2087/) (2026)
- [MultiBreak: A Scalable and Diverse Multi-turn Jailbreak Benchmark for Evaluating LLM Safety](https://arxiv.org/abs/2605.01687) (2026)
- [DialDefer: A Framework for Detecting and Mitigating LLM Dialogic Deference](https://aclanthology.org/2026.acl-long.2067/) (2026)
- [HarmBench: A Standardized Evaluation Framework for Automated Red Teaming and Robust Refusal](https://proceedings.mlr.press/v235/mazeika24a.html) (2024)
- [CoSafe: Evaluating Large Language Model Safety in Multi-Turn Dialogue Coreference](https://aclanthology.org/2024.emnlp-main.968/) (2024)
- [Great, Now Write an Article About That: The Crescendo Multi-Turn LLM Jailbreak Attack](https://www.usenix.org/conference/usenixsecurity25/presentation/russinovich) (2024)
- [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://proceedings.neurips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract-Datasets_and_Benchmarks.html) (2023)
- [SafetyKit: First Aid for Measuring Safety in Open-domain Conversational Systems](https://aclanthology.org/2022.acl-long.284/) (2022)
- [Bot-Adversarial Dialogue for Safe Conversational Agents](https://aclanthology.org/2021.naacl-main.235/) (2021)
- [Validity of psychological assessment: Validation of inferences from persons' responses and performances as scientific inquiry into score meaning](https://doi.org/10.1037/0003-066X.50.9.741) (1995)
- [Construct validity in psychological tests](https://doi.org/10.1037/h0040957) (1955)

**Safety checks on responses, dialogue and memory**

- [Robust and Efficient Guardrails with Latent Reasoning](https://aclanthology.org/2026.emnlp-main.2518/) (2026)
- [Scaling Misuse Detection with Self-Assessment](https://safeguards.anthropic.com/2026/self-assessment/) (2026)
- [FlexGuard: Continuous Risk Scoring for Strictness-Adaptive LLM Content Moderation](https://aclanthology.org/2026.acl-long.263/) (2026)
- [When Personalization Legitimizes Risks: Uncovering Safety Vulnerabilities in Personalized Dialogue Agents](https://aclanthology.org/2026.acl-long.1260/) (2026)
- [Qwen3Guard Technical Report](https://arxiv.org/abs/2510.14276) (2025)
- [WildGuard: Open One-Stop Moderation Tools for Safety Risks, Jailbreaks, and Refusals of LLMs](https://proceedings.neurips.cc/paper_files/paper/2024/hash/0f69b4b96a46f284b726fbd70f74fb3b-Abstract-Datasets_and_Benchmarks_Track.html) (2024)
- [LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d813d324dbf0598bbdc9c8e79740ed01-Abstract-Conference.html) (2024)
- [PrivacyLens: Evaluating Privacy Norm Awareness of Language Models in Action](https://proceedings.nips.cc/paper_files/paper/2024/hash/a2a7e58309d5190082390ff10ff3b2b8-Abstract-Datasets_and_Benchmarks_Track.html) (2024)
- [Language Models Hallucinate, but May Excel at Fact Verification](https://aclanthology.org/2024.naacl-long.62) (2024)
- [SelfCheckGPT: Zero-Resource Black-Box Hallucination Detection for Generative Large Language Models](https://aclanthology.org/2023.emnlp-main.557/) (2023)
- [ProsocialDialog: A Prosocial Backbone for Conversational Agents](https://aclanthology.org/2022.emnlp-main.267/) (2022)

**Activation-based risk detection**

- [Training activation classifiers for safety and alignment](https://openai.com/safety-alignment/training-activation-classifiers/) (2026)
- [Detecting High-Stakes Interactions with Activation Probes](https://proceedings.neurips.cc/paper_files/paper/2025/hash/b9501301a7a0f99e57406cc901f4e3ce-Abstract-Conference.html) (2025)
- [LLMs Encode Harmfulness and Refusal Separately](https://papers.neurips.cc/paper_files/paper/2025/hash/cd18539787d90e1d682d557c2c71b534-Abstract-Conference.html) (2025)
- [Enhancing Language Model Factuality via Activation-Based Confidence Calibration and Guided Decoding](https://aclanthology.org/2024.emnlp-main.583) (2024)
- [Representation Engineering: A Top-Down Approach to AI Transparency](https://arxiv.org/abs/2310.01405) (2023)

**Monitoring reasoning, plans and actions**

- [SoK: Intent-Oriented Systematization of Multi-Turn LLM Jailbreaks](https://arxiv.org/abs/2608.01117) (2026)
- [Constitutional Black-Box Monitoring for Scheming in LLM Agents](https://proceedings.mlr.press/v306/storf26a.html) (2026)
- [Reliable Weak-to-Strong Monitoring of LLM Agents](https://arxiv.org/abs/2508.19461) (2025)
- [ProbGuard: Proactive Runtime Monitoring for LLM Agent Safety via Probabilistic Prediction](https://doi.org/10.1145/3832783.3837413) (2025) \*
- [Monitoring Reasoning Models for Misbehavior and the Risks of Promoting Obfuscation](https://arxiv.org/abs/2503.11926) (2025)
- [AgentSpec: Customizable Runtime Enforcement for Safe and Reliable LLM Agents](https://doi.org/10.1145/3744916.3764546) (2025)
- [ShieldAgent: Shielding Agents via Verifiable Safety Policy Reasoning](https://proceedings.mlr.press/v267/chen25ae.html) (2025)
- [GuardAgent: Safeguard LLM Agents via Knowledge-Enabled Reasoning](https://proceedings.mlr.press/v267/xiang25a.html) (2024)
- [AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents](https://arxiv.org/abs/2406.13352) (2024)

**Post-training alignment**

- [Proactive Safety Alignment: Enabling Proactive Initiative in Multi-Turn Defence](https://aclanthology.org/2026.findings-emnlp.2208/) (2026)
- [Privacy Collapse: Benign Fine-Tuning Can Break Contextual Privacy in Language Models](https://aclanthology.org/2026.acl-long.400/) (2026)
- [Training LLMs for Honesty via Confessions](https://arxiv.org/abs/2512.08093) (2025)
- [OpenRubrics: Towards Scalable Synthetic Rubric Generation for Reward Modeling and LLM Alignment](https://aclanthology.org/2026.acl-long.791/) (2025)
- [FalseReject: A Resource for Improving Contextual Safety and Mitigating Over-Refusals in LLMs via Structured Reasoning](https://arxiv.org/abs/2505.08054) (2025)
- [Stress Testing Deliberative Alignment for Anti-Scheming Training](https://arxiv.org/abs/2509.15541) (2025)
- [From Hard Refusals to Safe-Completions: Toward Output-Centric Safety Training](https://arxiv.org/abs/2508.09224) (2025)
- [Rubrics as Rewards: Reinforcement Learning Beyond Verifiable Domains](https://proceedings.iclr.cc/paper_files/paper/2026/hash/cfd7bee7a651ee9af525098ef67a9e45-Abstract-Conference.html) (2025)
- [MTSA: Multi-turn Safety Alignment for LLMs through Multi-round Red-teaming](https://aclanthology.org/2025.acl-long.1282/) (2025)
- [Measuring Sycophancy of Language Models in Multi-turn Dialogues](https://aclanthology.org/2025.findings-emnlp.121/) (2025)
- [Contextual Integrity in LLMs via Reasoning and Reinforcement Learning](https://proceedings.neurips.cc/paper_files/paper/2025/hash/968591afcfe4ba889eccffb6a4ca2d45-Abstract-Conference.html) (2025)
- [Deliberative Alignment: Reasoning Enables Safer Language Models](https://arxiv.org/abs/2412.16339) (2024)
- [SecAlign: Defending Against Prompt Injection with Preference Optimization](https://doi.org/10.1145/3719027.3744836) (2024)
- [From Yes-Men to Truth-Tellers: Addressing Sycophancy in Large Language Models with Pinpoint Tuning](https://arxiv.org/abs/2409.01658) (2024)
- [Language Models Learn to Mislead Humans via RLHF](https://openreview.net/forum?id=xJljiPE6dg) (2024) \*
- [Linguistic Calibration of Long-Form Generations](https://proceedings.mlr.press/v235/band24a.html) (2024)
- [Improving Alignment and Robustness with Circuit Breakers](https://proceedings.neurips.cc/paper_files/paper/2024/hash/97ca7168c2c333df5ea61ece3b3276e1-Abstract-Conference.html) (2024)
- [Multi-turn Reinforcement Learning with Preference Human Feedback](https://proceedings.neurips.cc/paper_files/paper/2024/hash/d77a7b289361abff82bdd2fb537ae152-Abstract-Conference.html) (2024)
- [StruQ: Defending Against Prompt Injection with Structured Queries](https://www.usenix.org/conference/usenixsecurity25/presentation/chen-sizhe) (2024)
- [Towards understanding sycophancy in language models](https://arxiv.org/abs/2310.13548) (2023)
- [Simple synthetic data reduces sycophancy in large language models](https://arxiv.org/abs/2308.03958) (2023)
- [Open Problems and Fundamental Limitations of Reinforcement Learning from Human Feedback](https://openreview.net/forum?id=bx24KpJ4Eb) (2023) \*
- [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](https://proceedings.neurips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html) (2023)
- [Constitutional AI: Harmlessness from AI Feedback](https://arxiv.org/abs/2212.08073) (2022)
- [Training language models to follow instructions with human feedback](https://proceedings.neurips.cc/paper_files/paper/2022/hash/b1efde53be364a73914f58805a001731-Abstract-Conference.html) (2022)
- [The Effects of Reward Misspecification: Mapping and Mitigating Misaligned Models](https://openreview.net/forum?id=JYtwGwIL7ye) (2022) \*
- [Deep Reinforcement Learning from Human Preferences](https://proceedings.neurips.cc/paper_files/paper/2017/hash/d5e2c0adad503c91f91df240d0cd4e49-Abstract.html) (2017)

**Inference-time interventions**

- [Steering Dialogue Dynamics for Robustness against Multi-turn Jailbreaking Attacks](https://openreview.net/forum?id=dcyLr9xYoI) (2025)
- [Refusal in Language Models Is Mediated by a Single Direction](https://proceedings.neurips.cc/paper_files/paper/2024/hash/f545448535dfde4f9786555403ab7c49-Abstract.html) (2024)
- [SafeDecoding: Defending against Jailbreak Attacks via Safety-Aware Decoding](https://aclanthology.org/2024.acl-long.303/) (2024)
- [Steering Llama 2 via Contrastive Activation Addition](https://aclanthology.org/2024.acl-long.828/) (2024)
- [SCANS: Mitigating the Exaggerated Safety for LLMs via Safety-Conscious Activation Steering](https://ojs.aaai.org/index.php/AAAI/article/view/34521) (2024) \*
- [The Instruction Hierarchy: Training LLMs to Prioritize Privileged Instructions](https://arxiv.org/abs/2404.13208) (2024)
- [NeMo Guardrails: A Toolkit for Controllable and Safe LLM Applications with Programmable Rails](https://aclanthology.org/2023.emnlp-demo.40/) (2023)

**Memory controls, permissions and oversight**

- [The Oversight Game: Learning to Cooperatively Balance an AI Agent's Safety and Autonomy](https://proceedings.mlr.press/v306/overman26b.html) (2025)
- [Personalising AI assistance based on overreliance rate in AI-assisted decision making](https://doi.org/10.1145/3708359.3712128) (2025)
- [How AI and Human Behaviors Shape Psychosocial Effects of Extended Chatbot Use: A Longitudinal Randomized Controlled Study](https://arxiv.org/abs/2503.17473) (2025)
- [Position: AI Agents Need Authenticated Delegation](https://proceedings.mlr.press/v267/south25a.html) (2025)
- ["Ghost of the past": identifying and resolving privacy leakage from LLM’s memory through proactive user interaction](https://arxiv.org/abs/2410.14931) (2024)
- [AirGapAgent: Protecting Privacy-Conscious Conversational Agents](https://doi.org/10.1145/3658644.3690350) (2024)
- [To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI in AI-assisted Decision-making](https://doi.org/10.1145/3449287) (2021)

**Feedback and specification**

- [OpenAI Model Spec (18 August 2026 version)](https://model-spec.openai.com/2026-08-18.html) (2026)
- [Incorporating Diverse Perspectives in Cultural Alignment: Survey of Evaluation Benchmarks Through A Three-Dimensional Framework](https://aclanthology.org/2025.emnlp-main.862/) (2025)
- [Stress-Testing Model Specs Reveals Character Differences among Language Models](https://arxiv.org/abs/2510.07686) (2025)
- [On Targeted Manipulation and Deception when Optimizing LLMs for User Feedback](https://openreview.net/forum?id=Wf2ndb8nhf) (2024)
- [Investigating Cultural Alignment of Large Language Models](https://aclanthology.org/2024.acl-long.671/) (2024)
- [The PRISM Alignment Dataset: What Participatory, Representative and Individualised Human Feedback Reveals About the Subjective and Multicultural Alignment of Large Language Models](https://proceedings.neurips.cc/paper_files/paper/2024/hash/be2e1b68b44f2419e19f6c35a1b8cf35-Abstract-Datasets_and_Benchmarks_Track.html) (2024)
- [Position: A Roadmap to Pluralistic Alignment](https://proceedings.mlr.press/v235/sorensen24a.html) (2024)
- [DICES Dataset: Diversity in Conversational AI Evaluation for Safety](https://proceedings.neurips.cc/paper_files/paper/2023/hash/a74b697bce4cac6c91896372abaa8863-Abstract-Datasets_and_Benchmarks.html) (2023)
- [The benefits, risks and bounds of personalizing the alignment of large language models to individuals](https://doi.org/10.1038/s42256-024-00820-y) (2023)
- [Artificial Intelligence, Values, and Alignment](https://doi.org/10.1007/s11023-020-09539-2) (2020)

**Reliable evaluation and longitudinal evidence**

- [Large Language Models Often Know When They Are Being Evaluated](https://arxiv.org/abs/2505.23836) (2025)

## Adding a paper

Open a pull request that adds one line to the section where the paper fits:

```
- [Title](link) (YYYY) \*
```

Link to the published version if there is one, and to arXiv otherwise.

## Repository contents

- `figures/`: existing figures associated with the Review.
- `references.bib`: bibliography accompanying the Review.
- `venues-study/`: public reproducibility package, archived instructions, code and data.

Questions and corrections: open a GitHub issue.

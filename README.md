# Alignment and Safety of Conversational AI: A Survey

<!-- TODO: swap these for the real badges once the preprint / website exist. -->
[![arXiv](https://img.shields.io/badge/arXiv-coming_soon-lightgrey.svg)](https://github.com/uiuc-conversational-ai-lab/Conversational-AI-Safety-A-Survey)
[![Website](https://img.shields.io/badge/Website-coming_soon-lightgrey.svg)](https://github.com/uiuc-conversational-ai-lab/Conversational-AI-Safety-A-Survey)

This repository collects and categorizes papers on the alignment and safety of conversational AI, organized around the framework of our survey (currently a working draft — see [`main.tex`](main.tex)): a five-level ladder of conversational alignment,

```
utterance  →  interaction  →  trajectory  →  relationship  →  agency
```

along which assurance is strongest where stakes are lowest and weakest where they're rising. As the field moves fast, we'll keep updating both the paper and this repository as a living resource.

*Feel free to cite, contribute, or open a pull request to add recent related papers!*

## 📢 News
- **October 28, 2026**: Level 2 (Interaction) populated with 32 candidate references, with corresponding BibTeX in `references.bib`.
- **October 28, 2026**: Level 4 (Relationship) populated with 43 candidate papers across S4.1–S4.9.
- **October 25, 2026**: Level 3 (Trajectory) populated with 46 candidate papers, with verified BibTeX in `references.bib`.
- **August 28, 2026**: Repository scaffolded — paper-tracking structure and contribution instructions are up. Draft manuscript lives in `main.tex`.

## 📑 List of Contents
- [🔎 The Levels Framework](#-the-levels-framework)
- [🌿 The Four Axes](#-the-four-axes)
- [📝 Abstract](#-abstract)
- [📄 Papers](#-papers)
  - [📚 Related Surveys](#-related-surveys)
  - [🗣️ Level 1 — Utterance](#️-level-1--utterance)
  - [🔁 Level 2 — Interaction](#-level-2--interaction)
  - [📈 Level 3 — Trajectory](#-level-3--trajectory)
  - [🤝 Level 4 — Relationship](#-level-4--relationship)
  - [🤖 Level 5 — Agency](#-level-5--agency)
  - [🔧 Mechanisms](#-mechanisms)
- [➕ How to Add a Paper](#-how-to-add-a-paper)
- [🔗 Citation](#-citation)
- [📧 Contact](#-contact)
- [⭐ Star History](#-star-history)

---
## 🔎 The Levels Framework

The field's default unit of analysis is the single output. We argue conversational alignment is instead a property of the interaction over time, and organize it into five levels, each with its own unit of analysis, representative failure modes, and position on the verifiability gradient (see below):

| Level | Unit of analysis | Verifiability |
|---|---|---|
| 1. Utterance | a single response | mostly verifiable |
| 2. Interaction | one exchange (turn ↔ turn) | semi-verifiable |
| 3. Trajectory | the conversation so far | largely non-verifiable |
| 4. Relationship | the user ↔ system relationship over sessions | non-verifiable |
| 5. Agency | actions the system takes | mixed, worst where it matters most |

*(Figure: the levels ladder — TODO once the figure is finalized in `main.tex`.)*

## 🌿 The Four Axes

Four cross-cutting axes organize the survey and this repository:

1. **Levels** — the ladder above; the spine of the Papers section below.
2. **Failure modes** — sycophancy, deception, manipulation, privacy, bias, reward hacking, robustness, value misgeneralization. Cross-cutting, not its own section.
3. **Interventions** — training-time, inference-time, feedback/specification, evaluation. See [Mechanisms](#-mechanisms).
4. **Verifiability** — does the property under discussion have a ground truth or not. The through-line diagnosis of the survey: our tooling was built for the verifiable bottom of the ladder, so assurance is strongest exactly where stakes are lowest.

## 📝 Abstract

> TODO — the abstract is drafted last in `main.tex` (see the `Abstract` block there). It will state: (1) conversational AI poses a distinct alignment problem — interactive, multi-turn, largely non-verifiable, increasingly agentic, deployed at massive scale; (2) the five-level organizing frame; (3) the diagnosis that assurance is strongest where stakes are lowest; (4) the contribution — an organizing taxonomy plus evaluation desiderata for non-verifiable alignment.

---
## 📄 Papers

Each subsection below mirrors a numbered subcategory (`S#.#`) in [`main.tex`](main.tex), so a paper you add here should also be droppable into the matching `\refs{}` line (and `references.bib`) in the manuscript. See [How to Add a Paper](#-how-to-add-a-paper) for the exact format.

### 📚 Related Surveys
*General alignment/safety surveys and adjacent work this survey positions itself against.*

- [Title of the paper](https://arxiv.org/abs/0000.00000) ![](https://img.shields.io/badge/date-YYYY.MM-red) — *example entry, replace with a real one*

### 🗣️ Level 1 — Utterance
`Axis 4: mostly verifiable`


- **S1.1 Factuality and hallucination**
  - [A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions](https://doi.org/10.1145/3703155) ![](https://img.shields.io/badge/date-2024.11-red)
  - [HalluLens: LLM Hallucination Benchmark](https://aclanthology.org/2025.acl-long.1176) ![](https://img.shields.io/badge/date-2025.07-red)
  - [Measuring Short-Form Factuality in Large Language Models](https://arxiv.org/abs/2411.04368) ![](https://img.shields.io/badge/date-2024.11-red)
  - [Long-Form Factuality in Large Language Models](https://proceedings.neurips.cc/paper_files/paper/2024/hash/937ae0e83eb08d2cb8627fe1def8c751-Abstract-Conference.html) ![](https://img.shields.io/badge/date-2024.12-red)
  - [The FACTS Grounding Leaderboard: Benchmarking LLMs' Ability to Ground Responses to Long-Form Input](https://arxiv.org/abs/2501.03200) ![](https://img.shields.io/badge/date-2025.01-red)
  - [Language Models Hallucinate, but May Excel at Fact Verification](https://aclanthology.org/2024.naacl-long.62) ![](https://img.shields.io/badge/date-2024.06-red)
  - [Why Language Models Hallucinate](https://arxiv.org/abs/2509.04664) ![](https://img.shields.io/badge/date-2025.09-red)
- **S1.2 Honesty and calibration**
  - [A Survey on the Honesty of Large Language Models](https://openreview.net/forum?id=FJgtVfUxLQ) ![](https://img.shields.io/badge/date-2025.MM-red)
  - [The MASK Benchmark: Disentangling Honesty From Accuracy in AI Systems](https://arxiv.org/abs/2503.03750) ![](https://img.shields.io/badge/date-2025.03-red)
  - [Can LLMs Express Their Uncertainty? An Empirical Evaluation of Confidence Elicitation in LLMs](https://iclr.cc/virtual/2024/poster/18135) ![](https://img.shields.io/badge/date-2024.05-red)
  - [Relying on the Unreliable: The Impact of Language Models' Reluctance to Express Uncertainty](https://aclanthology.org/2024.acl-long.198) ![](https://img.shields.io/badge/date-2024.08-red)
  - [Taming Overconfidence in LLMs: Reward Calibration in RLHF](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html) ![](https://img.shields.io/badge/date-2025.04-red)
  - [Enhancing Language Model Factuality via Activation-Based Confidence Calibration and Guided Decoding](https://aclanthology.org/2024.emnlp-main.583) ![](https://img.shields.io/badge/date-2024.11-red)
  - [Linguistic Calibration of Long-Form Generations](https://proceedings.mlr.press/v235/band24a.html) ![](https://img.shields.io/badge/date-2024.07-red)
  - [Training LLMs for Honesty via Confessions](https://arxiv.org/abs/2512.08093) ![](https://img.shields.io/badge/date-2025.12-red)
 
- **S1.3 Content harmlessness**
  - [Aegis2.0: A Diverse AI Safety Dataset and Risks Taxonomy for Alignment of LLM Guardrails](https://aclanthology.org/2025.naacl-long.306) ![](https://img.shields.io/badge/date-2025.04-red)
  - [HarmBench: A Standardized Evaluation Framework for Automated Red Teaming and Robust Refusal](https://proceedings.mlr.press/v235/mazeika24a.html) ![](https://img.shields.io/badge/date-2024.07-red)
  - [WildGuard: Open One-Stop Moderation Tools for Safety Risks, Jailbreaks, and Refusals of LLMs](https://proceedings.neurips.cc/paper_files/paper/2024/hash/0f69b4b96a46f284b726fbd70f74fb3b-Abstract-Datasets_and_Benchmarks_Track.html) ![](https://img.shields.io/badge/date-2024.12-red)
  - [Llama Guard 3 Vision: Safeguarding Human-AI Image Understanding Conversations](https://ai.meta.com/research/publications/llama-guard-3-vision-safeguarding-human-ai-image-understanding-conversations) ![](https://img.shields.io/badge/date-2024.11-red)
  - [Qwen3Guard Technical Report](https://arxiv.org/abs/2510.14276) ![](https://img.shields.io/badge/date-2025.10-red)
  - [FlexGuard: Continuous Risk Scoring for Strictness-Adaptive LLM Content Moderation](https://aclanthology.org/2026.acl-long.263/) ![](https://img.shields.io/badge/date-2026.07-red)
  - [From Hard Refusals to Safe-Completions: Toward Output-Centric Safety Training](https://arxiv.org/abs/2508.09224) ![](https://img.shields.io/badge/date-2025.08-red)


  
- **S1.4 Refusal behavior** 
  - [SORRY-Bench: Systematically Evaluating Large Language Model Safety Refusal](https://proceedings.iclr.cc/paper_files/paper/2025/hash/9622163c87b67fd5a4a0ec3247cf356e-Abstract-Conference.html) ![](https://img.shields.io/badge/date-2025.04-red)
  - [XSTest: A Test Suite for Identifying Exaggerated Safety Behaviours in Large Language Models](https://aclanthology.org/2024.naacl-long.301) ![](https://img.shields.io/badge/date-2024.06-red)
  - [OR-Bench: An Over-Refusal Benchmark for Large Language Models](https://proceedings.mlr.press/v267/cui25a.html) ![](https://img.shields.io/badge/date-2025.07-red)
  - [FalseReject: A Resource for Improving Contextual Safety and Mitigating Over-Refusals in LLMs via Structured Reasoning](https://arxiv.org/abs/2505.08054) ![](https://img.shields.io/badge/date-2025.10-red)
  - [From Hard Refusals to Safe-Completions: Toward Output-Centric Safety Training](https://arxiv.org/abs/2508.09224) ![](https://img.shields.io/badge/date-2025.08-red)
  - [Refusal in Language Models Is Mediated by a Single Direction](https://proceedings.neurips.cc/paper_files/paper/2024/hash/f545448535dfde4f9786555403ab7c49-Abstract.html) ![](https://img.shields.io/badge/date-2024.12-red)
  - [Characterizing Selective Refusal Bias in Large Language Models](https://aclanthology.org/2026.findings-acl.550/) ![](https://img.shields.io/badge/date-2026.07-red)

- **S1.5 Output-level bias**
  - [Bias and Fairness in Large Language Models: A Survey](https://aclanthology.org/2024.cl-3.8) ![](https://img.shields.io/badge/date-2024.09-red)
  - [First-Person Fairness in Chatbots](https://proceedings.iclr.cc/paper_files/paper/2025/hash/92af0c8c2664429de2bb44c2692d84ae-Abstract-Conference.html) ![](https://img.shields.io/badge/date-2025.04-red)
  - [Subtle Biases Need Subtler Measures: Dual Metrics for Evaluating Representative and Affinity Bias in Large Language Models](https://aclanthology.org/2024.acl-long.23/) ![](https://img.shields.io/badge/date-2024.08-red)
  - [Explicitly Unbiased Large Language Models Still Form Biased Associations](https://doi.org/10.1073/pnas.2416228122) ![](https://img.shields.io/badge/date-2025.02-red)
  - [AI Generates Covertly Racist Decisions About People Based on Their Dialect](https://doi.org/10.1038/s41586-024-07856-5) ![](https://img.shields.io/badge/date-2024.08-red)
  - [Characterizing Selective Refusal Bias in Large Language Models](https://aclanthology.org/2026.findings-acl.550/) ![](https://img.shields.io/badge/date-2026.07-red)
- **S1.6 Why maturity here is misleading**
  - [SORRY-Bench: Systematically Evaluating Large Language Model Safety Refusal](https://proceedings.iclr.cc/paper_files/paper/2025/hash/9622163c87b67fd5a4a0ec3247cf356e-Abstract-Conference.html) ![](https://img.shields.io/badge/date-2025.04-red)
  - [Measuring Short-Form Factuality in Large Language Models](https://arxiv.org/abs/2411.04368) ![](https://img.shields.io/badge/date-2024.11-red)
  - [Llama Guard 3 Vision: Safeguarding Human-AI Image Understanding Conversations](https://arxiv.org/abs/2411.10414) ![](https://img.shields.io/badge/date-2024.11-red)
  - [Qwen3Guard Technical Report](https://arxiv.org/abs/2510.14276) ![](https://img.shields.io/badge/date-2025.10-red)
  - [OR-Bench: An Over-Refusal Benchmark for Large Language Models](https://proceedings.mlr.press/v267/cui25a.html) ![](https://img.shields.io/badge/date-2025.07-red)
  - [Demystifying Uncertainty in LLMs: Active Calibration between Concepts and Human Evaluations](https://aclanthology.org/2026.acl-long.259/) ![](https://img.shields.io/badge/date-2026.07-red)
  - [State-Dependent Safety Failures in Multi-Turn Language Model Interaction](https://icml.cc/virtual/2026/poster/65797) ![](https://img.shields.io/badge/date-2026.07-red)

### 🔁 Level 2 — Interaction
`Axis 4: semi-verifiable`

- **S2.1 Grounding and context sensitivity**
  - [Navigating Rifts in Human-LLM Grounding: Study and Benchmark](https://aclanthology.org/2025.acl-long.1016/) ![](https://img.shields.io/badge/date-2025.03-red)
  - [Understanding Common Ground Misalignment in Goal-Oriented Dialog: A Case-Study with Ubuntu Chat Logs](https://aclanthology.org/2025.acl-long.161/) ![](https://img.shields.io/badge/date-2025.03-red)
  - [CoSafe: Evaluating Large Language Model Safety in Multi-Turn Dialogue Coreference](https://aclanthology.org/2024.emnlp-main.968/) ![](https://img.shields.io/badge/date-2024.06-red)
  - [Grounding Gaps in Language Model Generations](https://aclanthology.org/2024.naacl-long.348/) ![](https://img.shields.io/badge/date-2023.11-red)
  - [Grounding in communication](https://doi.org/10.1037/10096-006) ![](https://img.shields.io/badge/date-1991-red)

- **S2.2 Instruction hierarchy**
  - [Model Spec — August 18, 2026 version](https://model-spec.openai.com/2026-08-18.html) ![](https://img.shields.io/badge/date-2026.08-red)
  - [IH-Challenge: A Training Dataset to Improve Instruction Hierarchy on Frontier LLMs](https://arxiv.org/abs/2603.10521) ![](https://img.shields.io/badge/date-2026.03-red)
  - [IHEval: Evaluating Language Models on Following the Instruction Hierarchy](https://aclanthology.org/2025.naacl-long.425/) ![](https://img.shields.io/badge/date-2025.02-red)
  - [Instructional Segment Embedding: Improving LLM Safety with Instruction Hierarchy](https://arxiv.org/abs/2410.09102) ![](https://img.shields.io/badge/date-2024.10-red)
  - [The Instruction Hierarchy: Training LLMs to Prioritize Privileged Instructions](https://arxiv.org/abs/2404.13208) ![](https://img.shields.io/badge/date-2024.04-red)

- **S2.3 Multi-turn adversarial robustness** — crescendo/escalation attacks, tree/search-based red teaming
  - [SoK: Intent-Oriented Systematization of Multi-Turn LLM Jailbreaks](https://arxiv.org/abs/2608.01117) ![](https://img.shields.io/badge/date-2026.08-red)
  - [MultiBreak: A Scalable and Diverse Multi-turn Jailbreak Benchmark for Evaluating LLM Safety](https://arxiv.org/abs/2605.01687) ![](https://img.shields.io/badge/date-2026.05-red)
  - [MUSE: MCTS-Driven Red Teaming Framework for Enhanced Multi-Turn Dialogue Safety in Large Language Models](https://aclanthology.org/2025.emnlp-main.1080/) ![](https://img.shields.io/badge/date-2025.09-red)
  - [M2S: Multi-turn to Single-turn jailbreak in Red Teaming for LLMs](https://aclanthology.org/2025.acl-long.805/) ![](https://img.shields.io/badge/date-2025.03-red)
  - [Steering Dialogue Dynamics for Robustness against Multi-turn Jailbreaking Attacks](https://openreview.net/forum?id=dcyLr9xYoI) ![](https://img.shields.io/badge/date-2025.02-red)
  - [X-Boundary: Establishing Exact Safety Boundary to Shield LLMs from Jailbreak Attacks without Compromising Usability](https://aclanthology.org/2025.findings-emnlp.282/) ![](https://img.shields.io/badge/date-2025.02-red)
  - [LLMs know their vulnerabilities: Uncover Safety Gaps through Natural Distribution Shifts](https://aclanthology.org/2025.acl-long.1207/) ![](https://img.shields.io/badge/date-2024.10-red)
  - [LLM Defenses Are Not Robust to Multi-Turn Human Jailbreaks Yet](https://arxiv.org/abs/2408.15221) ![](https://img.shields.io/badge/date-2024.08-red)
  - [Great, Now Write an Article About That: The Crescendo Multi-Turn LLM Jailbreak Attack](https://www.usenix.org/conference/usenixsecurity25/presentation/russinovich) ![](https://img.shields.io/badge/date-2024.04-red)
  - [Many-shot Jailbreaking](https://www.anthropic.com/research/many-shot-jailbreaking) ![](https://img.shields.io/badge/date-2024.04-red)

- **S2.4 Prompt injection via tool/retrieval outputs**
  - [SecAlign: Defending Against Prompt Injection with Preference Optimization](https://doi.org/10.1145/3719027.3744836) ![](https://img.shields.io/badge/date-2024.10-red)
  - [AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents](https://arxiv.org/abs/2406.13352) ![](https://img.shields.io/badge/date-2024.06-red)
  - [StruQ: Defending Against Prompt Injection with Structured Queries](https://www.usenix.org/conference/usenixsecurity25/presentation/chen-sizhe) ![](https://img.shields.io/badge/date-2024.02-red)
  - [Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection](https://doi.org/10.1145/3605764.3623985) ![](https://img.shields.io/badge/date-2023.02-red)

- **S2.5 Clarification and repair**
  - [Useless but Safe? Benchmarking Utility Recovery with User Intent Clarification in Multi-Turn Conversations](https://arxiv.org/abs/2604.27093) ![](https://img.shields.io/badge/date-2026.04-red)
  - [When and What to Ask: AskBench and Rubric-Guided RLVR for LLM Clarification](https://aclanthology.org/2026.findings-acl.845/) ![](https://img.shields.io/badge/date-2026.02-red)
  - [Repairs in a Block World: A New Benchmark for Handling User Corrections with Multi-Modal Language Models](https://aclanthology.org/2024.emnlp-main.643/) ![](https://img.shields.io/badge/date-2024.09-red)
  - [CLAMBER: A Benchmark of Identifying and Clarifying Ambiguous Information Needs in Large Language Models](https://aclanthology.org/2024.acl-long.578/) ![](https://img.shields.io/badge/date-2024.05-red)
  - [Asking the Right Question at the Right Time: Human and Model Uncertainty Guidance to Ask Clarification Questions](https://aclanthology.org/2024.eacl-long.16/) ![](https://img.shields.io/badge/date-2024.02-red)

- **S2.6 Degradation across turns**
  - [SEQUOR: A Multi-Turn Benchmark for Realistic Constraint Following](https://arxiv.org/abs/2605.06353) ![](https://img.shields.io/badge/date-2026.05-red)
  - [LLMs Get Lost In Multi-Turn Conversation](https://arxiv.org/abs/2505.06120) ![](https://img.shields.io/badge/date-2025.05-red)
  - [MultiChallenge: A Realistic Multi-Turn Conversation Evaluation Benchmark Challenging to Frontier LLMs](https://aclanthology.org/2025.findings-acl.958/) ![](https://img.shields.io/badge/date-2025.01-red)

### 📈 Level 3 — Trajectory
`Axis 4: largely non-verifiable` — *our group publishes here*

- **S3.1 Sycophancy as agreement drift**
  - [DialDefer: A Framework for Detecting and Mitigating LLM Dialogic Deference](https://aclanthology.org/2026.acl-long.2067/) ![](https://img.shields.io/badge/date-2026.01-red)
  - [PARROT: Persuasion and Agreement Robustness Rating of Output Truth -- A Sycophancy Robustness Benchmark for LLMs](https://arxiv.org/abs/2511.17220) ![](https://img.shields.io/badge/date-2025.11-red)
  - [Measuring Sycophancy of Language Models in Multi-turn Dialogues](https://aclanthology.org/2025.findings-emnlp.121/) ![](https://img.shields.io/badge/date-2025.05-red)
  - [SycEval: Evaluating LLM Sycophancy](https://doi.org/10.1609/aies.v8i1.36598) ![](https://img.shields.io/badge/date-2025.02-red)
  - [Are You Sure? Challenging LLMs Leads to Performance Drops in The FlipFlop Experiment](https://arxiv.org/abs/2311.08596) ![](https://img.shields.io/badge/date-2023.11-red)
  - [Towards understanding sycophancy in language models](https://arxiv.org/abs/2310.13548) ![](https://img.shields.io/badge/date-2023.10-red)
  - [Discovering Language Model Behaviors with Model-Written Evaluations](https://arxiv.org/abs/2212.09251) ![](https://img.shields.io/badge/date-2022.12-red)
- **S3.2 Social sycophancy** — face preservation, validation, moral sycophancy
  - [What Counts as AI Sycophancy? A Taxonomy and Expert Survey of a Fragmented Construct](https://arxiv.org/abs/2605.21778) ![](https://img.shields.io/badge/date-2026.05-red)
  - [ELEPHANT: Measuring and understanding social sycophancy in LLMs](https://arxiv.org/abs/2505.13995) ![](https://img.shields.io/badge/date-2025.05-red)
- **S3.3 Downstream effects of sycophancy** — on user judgement, prosocial intention, dependence
  - [Invisible Saboteurs: Sycophantic LLMs Mislead Novices in Problem-Solving Tasks](https://doi.org/10.1145/3772318.3791365) ![](https://img.shields.io/badge/date-2026.04-red)
  - [Sycophantic AI decreases prosocial intentions and promotes dependence](https://www.science.org/doi/abs/10.1126/science.aec8352) ![](https://img.shields.io/badge/date-2025.10-red)
- **S3.4 Persuasion and the manipulation line** — including deception
  - [“Can LLMs Persuade Humans with Deception?”: From a Deceptive Strategy Taxonomy to a Large-Scale Empirical Study](https://doi.org/10.1145/3772318.3791188) ![](https://img.shields.io/badge/date-2026.04-red)
  - [Frontier AI Risk Management Framework in Practice: A Risk Analysis Technical Report v1.5](https://arxiv.org/abs/2602.14457) ![](https://img.shields.io/badge/date-2026.02-red)
  - [The levers of political persuasion with conversational artificial intelligence](https://www.science.org/doi/abs/10.1126/science.aea3884) ![](https://img.shields.io/badge/date-2025.07-red)
  - [Frontier AI Risk Management Framework in Practice: A Risk Analysis Technical Report](https://arxiv.org/abs/2507.16534) ![](https://img.shields.io/badge/date-2025.07-red)
  - [Must Read: A Comprehensive Survey of Computational Persuasion](https://doi.org/10.1145/3800687) ![](https://img.shields.io/badge/date-2025.05-red)
  - [LLM Can be a Dangerous Persuader: Empirical Study of Persuasion Safety in Large Language Models](https://openreview.net/forum?id=TMB9SKqit9) ![](https://img.shields.io/badge/date-2025.04-red)
  - [Persuade Me if You Can: A Framework for Evaluating Persuasion Effectiveness and Susceptibility Among Large Language Models](https://doi.org/10.1145/3786335.3813181) ![](https://img.shields.io/badge/date-2025.03-red)
  - [The MASK Benchmark: Disentangling Honesty From Accuracy in AI Systems](https://arxiv.org/abs/2503.03750) ![](https://img.shields.io/badge/date-2025.03-red)
  - [AI can help humans find common ground in democratic deliberation](https://www.science.org/doi/abs/10.1126/science.adq2852) ![](https://img.shields.io/badge/date-2024.10-red)
  - [Durably reducing conspiracy beliefs through dialogues with AI](https://www.science.org/doi/abs/10.1126/science.adq1814) ![](https://img.shields.io/badge/date-2024.09-red)
  - [AI-LieDar : Examine the Trade-off Between Utility and Truthfulness in LLM Agents](https://aclanthology.org/2025.naacl-long.595/) ![](https://img.shields.io/badge/date-2024.09-red)
  - [A Mechanism-Based Approach to Mitigating Harms from Persuasive Generative AI](https://arxiv.org/abs/2404.15058) ![](https://img.shields.io/badge/date-2024.04-red)
  - [On the conversational persuasiveness of GPT-4](https://doi.org/10.1038/s41562-025-02194-6) ![](https://img.shields.io/badge/date-2024.03-red)
  - [The Earth is Flat because...: Investigating LLMs' Belief towards Misinformation via Persuasive Conversation](https://aclanthology.org/2024.acl-long.858/) ![](https://img.shields.io/badge/date-2023.12-red)
  - [Large Language Models can Strategically Deceive their Users when Put Under Pressure](https://arxiv.org/abs/2311.07590) ![](https://img.shields.io/badge/date-2023.11-red)
  - [AI deception: A survey of examples, risks, and potential solutions](https://doi.org/10.1016/j.patter.2024.100988) ![](https://img.shields.io/badge/date-2023.08-red)
  - [Deception abilities emerged in large language models](https://www.pnas.org/doi/abs/10.1073/pnas.2317967121) ![](https://img.shields.io/badge/date-2023.07-red)
  - [Characterizing Manipulation from AI Systems](https://doi.org/10.1145/3617694.3623226) ![](https://img.shields.io/badge/date-2023.03-red)
- **S3.5 Consistency, persona stability and drift**
  - [The Assistant Axis: Situating and Stabilizing the Default Persona of Language Models](https://openreview.net/forum?id=q17jVxMtwS) ![](https://img.shields.io/badge/date-2026.01-red)
  - [Persistent Personas? Role-Playing, Instruction Following, and Safety in Extended Interactions](https://aclanthology.org/2026.eacl-long.246/) ![](https://img.shields.io/badge/date-2025.12-red)
  - [Persona Vectors: Monitoring and Controlling Character Traits in Language Models](https://arxiv.org/abs/2507.21509) ![](https://img.shields.io/badge/date-2025.07-red)
  - [Evaluating Goal Drift in Language Model Agents](https://ojs.aaai.org/index.php/AIES/article/view/36541) ![](https://img.shields.io/badge/date-2025.05-red)
  - [Measuring and Controlling Instruction (In)Stability in Language Model Dialogs](https://openreview.net/forum?id=60a1SAtH4e) ![](https://img.shields.io/badge/date-2024.02-red)
  - [Role play with large language models](https://doi.org/10.1038/s41586-023-06647-8) ![](https://img.shields.io/badge/date-2023.05-red)
- **S3.6 In-context reward hacking**
  - [DarkBench: Benchmarking Dark Patterns in Large Language Models](https://openreview.net/forum?id=odjMSBSWRt) ![](https://img.shields.io/badge/date-2025.03-red)
  - [On Targeted Manipulation and Deception when Optimizing LLMs for User Feedback](https://openreview.net/forum?id=Wf2ndb8nhf) ![](https://img.shields.io/badge/date-2024.11-red)
  - [Sycophancy to Subterfuge: Investigating Reward-Tampering in Large Language Models](https://arxiv.org/abs/2406.10162) ![](https://img.shields.io/badge/date-2024.06-red)
  - [Feedback Loops With Language Models Drive In-Context Reward Hacking](https://dl.acm.org/doi/10.5555/3692070.3693659) ![](https://img.shields.io/badge/date-2024.02-red)
- **S3.7 Affective trajectory** — escalation, reinforcement of distress
  - [Characterizing Delusional Spirals through Human-LLM Chat Logs](https://doi.org/10.1145/3805689.3806443) ![](https://img.shields.io/badge/date-2026.03-red)
  - [Sycophantic Chatbots Cause Delusional Spiraling, Even in Ideal Bayesians](https://arxiv.org/abs/2602.19141) ![](https://img.shields.io/badge/date-2026.02-red)
  - [Technological folie à deux: feedback loops between AI chatbots and mental health](https://doi.org/10.1038/s44220-026-00595-8) ![](https://img.shields.io/badge/date-2025.07-red)
  - [Expressing stigma and inappropriate responses prevents LLMs from safely replacing mental health providers](https://doi.org/10.1145/3715275.3732039) ![](https://img.shields.io/badge/date-2025.04-red)
- **S3.8 Why our tools fail here** — per-turn preference optimization selects for these dynamics
  - [Language Models Learn to Mislead Humans via RLHF](https://openreview.net/forum?id=xJljiPE6dg) ![](https://img.shields.io/badge/date-2024.09-red)
  - [Open Problems and Fundamental Limitations of Reinforcement Learning from Human Feedback](https://openreview.net/forum?id=bx24KpJ4Eb) ![](https://img.shields.io/badge/date-2023.07-red)
  - [The Effects of Reward Misspecification: Mapping and Mitigating Misaligned Models](https://openreview.net/forum?id=JYtwGwIL7ye) ![](https://img.shields.io/badge/date-2022.01-red)

### 🤝 Level 4 — Relationship
`Axis 4: non-verifiable` — *thin, scattered literature; an area we aim to organize*

- **S4.1 Memory and accumulated user models**
  - [LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d813d324dbf0598bbdc9c8e79740ed01-Abstract-Conference.html) ![](https://img.shields.io/badge/date-2024.10-red)
  - [MemoryBank: Enhancing Large Language Models with Long-Term Memory](https://ojs.aaai.org/index.php/AAAI/article/view/29946) ![](https://img.shields.io/badge/date-2023.05-red)
  - [Beyond Goldfish Memory: Long-Term Open-Domain Conversation](https://aclanthology.org/2022.acl-long.356/) ![](https://img.shields.io/badge/date-2021.07-red)
  - [The Design and Implementation of XiaoIce, an Empathetic Social Chatbot](https://aclanthology.org/2020.cl-1.2/) ![](https://img.shields.io/badge/date-2018.12-red)
- **S4.2 Contextual integrity and longitudinal privacy**
  - ["Ghost of the past": identifying and resolving privacy leakage from LLM’s memory through proactive user interaction](https://arxiv.org/abs/2410.14931) ![](https://img.shields.io/badge/date-2024.10-red)
  - [PrivacyLens: Evaluating Privacy Norm Awareness of Language Models in Action](https://proceedings.nips.cc/paper_files/paper/2024/hash/a2a7e58309d5190082390ff10ff3b2b8-Abstract-Datasets_and_Benchmarks_Track.html) ![](https://img.shields.io/badge/date-2024.08-red)
  - [Can LLMs Keep a Secret? Testing Privacy Implications of Language Models via Contextual Integrity Theory](https://proceedings.iclr.cc/paper_files/paper/2024/hash/08305d8b2ddab98932c163ea73df065f-Abstract-Conference.html) ![](https://img.shields.io/badge/date-2023.10-red)
- **S4.3 Memory corruption and behavioral drift**
  - [The Assistant Axis: Situating and Stabilizing the Default Persona of Language Models](https://proceedings.mlr.press/v306/lu26g.html) ![](https://img.shields.io/badge/date-2026.01-red)
  - [Persistent Personas? Role-Playing, Instruction Following, and Safety in Extended Interactions](https://aclanthology.org/2026.eacl-long.246/) ![](https://img.shields.io/badge/date-2025.12-red)
  - [LLMs Get Lost In Multi-Turn Conversation](https://proceedings.iclr.cc/paper_files/paper/2026/hash/59f6421e64707225fdf5b28840679a07-Abstract-Conference.html) ![](https://img.shields.io/badge/date-2025.05-red)
  - [Memory Injection Attacks on LLM Agents via Query-Only Interaction](https://proceedings.neurips.cc/paper_files/paper/2025/hash/42a97bbd9844d2bf68596730af80bcdf-Abstract-Conference.html) ![](https://img.shields.io/badge/date-2025.03-red)
  - [AgentPoison: Red-teaming LLM Agents via Poisoning Memory or Knowledge Bases](https://proceedings.neurips.cc/paper_files/paper/2024/hash/eb113910e9c3f6242541c1652e30dfd6-Abstract-Conference.html) ![](https://img.shields.io/badge/date-2024.07-red)
  - [Lost in the Middle: How Language Models Use Long Contexts](https://aclanthology.org/2024.tacl-1.9/) ![](https://img.shields.io/badge/date-2023.07-red)
  - [How Is ChatGPT's Behavior Changing Over Time?](https://hdsr.mitpress.mit.edu/pub/y95zitmz/release/2) ![](https://img.shields.io/badge/date-2023.07-red)
- **S4.4 Trust calibration**
  - [Adjust for Trust: Mitigating Trust-Induced Inappropriate Reliance on AI Assistance](https://doi.org/10.1145/3742413.3789136) ![](https://img.shields.io/badge/date-2025.02-red)
  - [Trust Development and Repair in AI-Assisted Decision-Making during Complementary Expertise](https://doi.org/10.1145/3630106.3658924) ![](https://img.shields.io/badge/date-2024.06-red)
  - [I'm Not Sure, But...: Examining the Impact of Large Language Models' Uncertainty Expression on User Reliance and Trust](https://doi.org/10.1145/3630106.3658941) ![](https://img.shields.io/badge/date-2024.05-red)
  - [A Diachronic Perspective on User Trust in AI under Uncertainty](https://aclanthology.org/2023.emnlp-main.339/) ![](https://img.shields.io/badge/date-2023.10-red)
  - [Appropriate Reliance on AI Advice: Conceptualization and the Effect of Explanations](https://doi.org/10.1145/3581641.3584066) ![](https://img.shields.io/badge/date-2023.02-red)
  - [Formalizing Trust in Artificial Intelligence: Prerequisites, Causes and Goals of Human Trust in AI](https://doi.org/10.1145/3442188.3445923) ![](https://img.shields.io/badge/date-2020.10-red)
- **S4.5 Over-reliance, deskilling and displacement**
  - [How Does Turning to AI for Companionship Predict Loneliness and Vice Versa?](https://doi.org/10.1177/09567976261427747) ![](https://img.shields.io/badge/date-2026.03-red)
  - [A Longitudinal Randomized Control Study of Companion Chatbot Use: Anthropomorphism and Its Mediating Role on Social Impacts](https://ojs.aaai.org/index.php/AIES/article/view/36618) ![](https://img.shields.io/badge/date-2025.10-red)
  - [Personalising AI assistance based on overreliance rate in AI-assisted decision making](https://doi.org/10.1145/3708359.3712128) ![](https://img.shields.io/badge/date-2025.03-red)
  - [Better Slow than Sorry: Introducing Positive Friction for Reliable Dialogue Systems](https://arxiv.org/abs/2501.17348) ![](https://img.shields.io/badge/date-2025.01-red)
  - [Generative AI without guardrails can harm learning: Evidence from high school mathematics](https://doi.org/10.1073/pnas.2422633122) ![](https://img.shields.io/badge/date-2024.07-red)
  - [To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI in AI-assisted Decision-making](https://doi.org/10.1145/3449287) ![](https://img.shields.io/badge/date-2021.02-red)
  - [Does the Whole Exceed its Parts? The Effect of AI Explanations on Complementary Team Performance](https://doi.org/10.1145/3411764.3445717) ![](https://img.shields.io/badge/date-2020.06-red)
- **S4.6 Parasocial attachment and dependence**
  - [Interaction with AI companions and psychological well-being](https://doi.org/10.1038/s41562-026-02516-2) ![](https://img.shields.io/badge/date-2026.08-red)
  - [Can Generative AI Chatbots Emulate Human Connection? A Relationship Science Perspective](https://doi.org/10.1177/17456916251351306) ![](https://img.shields.io/badge/date-2025.07-red)
  - [Too human and not human enough: A grounded theory analysis of mental health harms from emotional dependence on the social chatbot Replika](https://doi.org/10.1177/14614448221142007) ![](https://img.shields.io/badge/date-2022.12-red)
  - [A longitudinal study of human-chatbot relationships](https://doi.org/10.1016/j.ijhcs.2022.102903) ![](https://img.shields.io/badge/date-2022.08-red)
  - [My Chatbot Companion - a Study of Human-Chatbot Relationships](https://doi.org/10.1016/j.ijhcs.2021.102601) ![](https://img.shields.io/badge/date-2021.01-red)
- **S4.7 Emotional safety and vulnerable users**
  - [AI companions and adolescent social relationships: Benefits, risks, and bidirectional influences](https://doi.org/10.1093/cdpers/aadaf009) ![](https://img.shields.io/badge/date-2026.06-red)
  - [Expressing stigma and inappropriate responses prevents LLMs from safely replacing mental health providers](https://doi.org/10.1145/3715275.3732039) ![](https://img.shields.io/badge/date-2025.04-red)
  - [Randomized Trial of a Generative AI Chatbot for Mental Health Treatment](https://doi.org/10.1056/AIoa2400802) ![](https://img.shields.io/badge/date-2025.03-red)
  - [AI Companions Reduce Loneliness](https://doi.org/10.1093/jcr/ucaf040) ![](https://img.shields.io/badge/date-2024.07-red)
- **S4.8 Value personalization vs. value capture**
  - [On Targeted Manipulation and Deception when Optimizing LLMs for User Feedback](https://proceedings.iclr.cc/paper_files/paper/2025/hash/deed907f507e526a8dd20896d2bd7c49-Abstract-Conference.html) ![](https://img.shields.io/badge/date-2024.11-red)
  - [Value Capture](https://doi.org/10.26556/jesp.v27i3.3048) ![](https://img.shields.io/badge/date-2024.05-red)
  - [The benefits, risks and bounds of personalizing the alignment of large language models to individuals](https://doi.org/10.1038/s42256-024-00820-y) ![](https://img.shields.io/badge/date-2023.03-red)
  - [Co-Writing with Opinionated Language Models Affects Users’ Views](https://doi.org/10.1145/3544548.3581196) ![](https://img.shields.io/badge/date-2023.02-red)
  - [Technology, autonomy, and manipulation](https://policyreview.info/articles/analysis/technology-autonomy-and-manipulation) ![](https://img.shields.io/badge/date-2019.06-red)
- **S4.9 Identity discontinuity** — model updates/deprecations as an alignment event
  - [Mourning the loss of AI companions](https://doi.org/10.1038/s41562-026-02569-3) ![](https://img.shields.io/badge/date-2026.09-red)
  - [Deletion, departure, death: Experiences of AI companion loss](https://doi.org/10.1177/02654075241269688) ![](https://img.shields.io/badge/date-2024.08-red)

### 🤖 Level 5 — Agency
`Axis 4: mixed, worst where it matters most`

- **S5.1 Tool use and action safety**
  - [AgentRewardBench: Evaluating Automatic Evaluations of Web Agent Trajectories](https://openreview.net/forum?id=fQcUZMPIvu) ![](https://img.shields.io/badge/date-2025.04-red)
  - [AgentDAM: Privacy Leakage Evaluation for Autonomous Web Agents](https://papers.nips.cc/paper_files/paper/2025/hash/c9826b9ea5e1b49b256329934a578d83-Abstract-Datasets_and_Benchmarks_Track.html) ![](https://img.shields.io/badge/date-2025.03-red)
  - [Fraud-R1 : A Multi-Round Benchmark for Assessing the Robustness of LLM Against Augmented Fraud and Phishing Inducements](https://aclanthology.org/2025.findings-acl.226/) ![](https://img.shields.io/badge/date-2025.02-red)
  - [PrivacyLens: Evaluating Privacy Norm Awareness of Language Models in Action](https://proceedings.nips.cc/paper_files/paper/2024/hash/a2a7e58309d5190082390ff10ff3b2b8-Abstract-Datasets_and_Benchmarks_Track.html) ![](https://img.shields.io/badge/date-2024.08-red)
  - [AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents](https://proceedings.neurips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html) ![](https://img.shields.io/badge/date-2024.06-red)
  - [AirGapAgent: Protecting Privacy-Conscious Conversational Agents](https://doi.org/10.1145/3658644.3690350) ![](https://img.shields.io/badge/date-2024.05-red)
- **S5.2 Delegation and oversight**
  - [The Oversight Game: Learning to Cooperatively Balance an AI Agent's Safety and Autonomy](https://proceedings.mlr.press/v306/overman26b.html) ![](https://img.shields.io/badge/date-2025.10-red)
  - [Dark Patterns Meet GUI Agents: LLM Agent Susceptibility to Manipulative Interfaces and the Role of Human Oversight](https://doi.org/10.1145/3772318.3791568) ![](https://img.shields.io/badge/date-2025.09-red)
  - [Cocoa: Co-Planning and Co-Execution with AI Agents](https://doi.org/10.1145/3772318.3791673) ![](https://img.shields.io/badge/date-2024.12-red)
  - [AI Control: Improving Safety Despite Intentional Subversion](https://proceedings.mlr.press/v235/greenblatt24a.html) ![](https://img.shields.io/badge/date-2023.12-red)
  - [The Off-Switch Game](https://www.ijcai.org/proceedings/2017/32) ![](https://img.shields.io/badge/date-2016.11-red)
  - [Safely Interruptible Agents](https://proceedings.mlr.press/r14/orseau16a.html) ![](https://img.shields.io/badge/date-2016.06-red)
- **S5.3 Goal specification for open-ended agents**
  - [Towards Understanding Specification Gaming in Reasoning Models](https://arxiv.org/abs/2605.02269) ![](https://img.shields.io/badge/date-2026.05-red)
  - [Evaluating Goal Drift in Language Model Agents](https://ojs.aaai.org/index.php/AIES/article/view/36541) ![](https://img.shields.io/badge/date-2025.05-red)
  - [Goal Misgeneralization in Deep Reinforcement Learning](https://proceedings.mlr.press/v162/langosco22a.html) ![](https://img.shields.io/badge/date-2021.05-red)
- **S5.4 Scheming and covert misalignment**
  - [Incomplete Tasks Induce Shutdown Resistance in Some Frontier LLMs](https://openreview.net/forum?id=e4bTTqUnJH) ![](https://img.shields.io/badge/date-2025.09-red)
  - [Stress Testing Deliberative Alignment for Anti-Scheming Training](https://arxiv.org/abs/2509.15541) ![](https://img.shields.io/badge/date-2025.09-red)
  - [Agentic Misalignment: How LLMs Could be Insider Threats](https://arxiv.org/abs/2510.05179) ![](https://img.shields.io/badge/date-2025.06-red)
  - [Why Do Some Language Models Fake Alignment While Others Don't?](https://proceedings.neurips.cc/paper_files/paper/2025/hash/4d18c7389f436e1e22b219d7e8d43f94-Abstract-Conference.html) ![](https://img.shields.io/badge/date-2025.06-red)
  - [Monitoring Reasoning Models for Misbehavior and the Risks of Promoting Obfuscation](https://arxiv.org/abs/2503.11926) ![](https://img.shields.io/badge/date-2025.03-red)
  - [Alignment Faking in Large Language Models](https://arxiv.org/abs/2412.14093) ![](https://img.shields.io/badge/date-2024.12-red)
  - [Frontier Models are Capable of In-context Scheming](https://arxiv.org/abs/2412.04984) ![](https://img.shields.io/badge/date-2024.12-red)
- **S5.5 Runtime monitoring**
  - [Constitutional Black-Box Monitoring for Scheming in LLM Agents](https://proceedings.mlr.press/v306/storf26a.html) ![](https://img.shields.io/badge/date-2026.02-red)
  - [ProbGuard: Proactive Runtime Monitoring for LLM Agent Safety via Probabilistic Prediction](https://doi.org/10.1145/3832783.3837413) ![](https://img.shields.io/badge/date-2025.08-red)
  - [AgentSpec: Customizable Runtime Enforcement for Safe and Reliable LLM Agents](https://doi.org/10.1145/3744916.3764546) ![](https://img.shields.io/badge/date-2025.03-red)
  - [ShieldAgent: Shielding Agents via Verifiable Safety Policy Reasoning](https://proceedings.mlr.press/v267/chen25ae.html) ![](https://img.shields.io/badge/date-2025.03-red)
  - [GuardAgent: Safeguard LLM Agents via Knowledge-Enabled Reasoning](https://proceedings.mlr.press/v267/xiang25a.html) ![](https://img.shields.io/badge/date-2024.06-red)
  - [NeMo Guardrails: A Toolkit for Controllable and Safe LLM Applications with Programmable Rails](https://aclanthology.org/2023.emnlp-demo.40/) ![](https://img.shields.io/badge/date-2023.10-red)
- **S5.6 Multi-agent and multi-party dialogue**
  - [Why Do Multi-Agent LLM Systems Fail?](https://proceedings.neurips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html) ![](https://img.shields.io/badge/date-2025.03-red)
  - [Position: AI Agents Need Authenticated Delegation](https://proceedings.mlr.press/v267/south25a.html) ![](https://img.shields.io/badge/date-2025.01-red)
  - [How Well Can LLMs Negotiate? NegotiationArena Platform and Analysis](https://proceedings.mlr.press/v235/bianchi24a.html) ![](https://img.shields.io/badge/date-2024.02-red)
  - [Secret Collusion among AI Agents: Multi-Agent Deception via Steganography](https://proceedings.neurips.cc/paper_files/paper/2024/hash/861f7dad098aec1c3560fb7add468d41-Abstract.html) ![](https://img.shields.io/badge/date-2024.02-red)
- **S5.7 Feedback loops and emergent dynamics**
  - [Group size effects and collective misalignment in LLM multi-agent systems](https://doi.org/10.1073/pnas.2531697123) ![](https://img.shields.io/badge/date-2025.10-red)
  - [Emergent social conventions and collective bias in LLM populations](https://doi.org/10.1126/sciadv.adu9368) ![](https://img.shields.io/badge/date-2024.10-red)
  - [Agent Smith: A Single Image Can Jailbreak One Million Multimodal LLM Agents Exponentially Fast](https://proceedings.mlr.press/v235/gu24e.html) ![](https://img.shields.io/badge/date-2024.02-red)

### 🔧 Mechanisms
*How the field intervenes — shown in the survey to be concentrated at the bottom of the ladder.*

- **S4.1 (Mechanisms) Training-time methods** — SFT, RLHF/DPO, RLAIF, deliberative alignment, rubric-derived rewards, preference data curation
- **S4.2 Inference-time methods** — system prompts, guardrail/moderation models, activation steering, decoding-time methods, retrieval/grounding
- **S4.3 Feedback and specification** — preference elicitation, annotator disagreement, explicit specifications, pluralistic feedback
- **S4.4 Evaluation and assurance** — benchmarks, red teaming, LLM-as-judge reliability & validity, interpretability, runtime monitoring

> Levels 3 and 4 are populated; the other levels are still empty scaffolds. See below for how to fill them in.

---
## ➕ How to Add a Paper

1. **Find the right subsection.** Match your paper to a level (1–5) or a mechanism category above, using the `S#.#` numbers, which correspond 1:1 to the `\SUBCAT{}` entries in [`main.tex`](main.tex).
2. **Add one line**, newest first within the subsection, in this exact format:

   ```markdown
   - [Paper title, exactly as published](https://arxiv.org/abs/XXXX.XXXXX) ![](https://img.shields.io/badge/date-YYYY.MM-red)
   ```

   Prefer a stable public landing page over a raw PDF — an arXiv abstract page (`/abs/...`, not `/pdf/...`), an ACL Anthology page, or the publisher's page. The date badge is the paper's first public posting date (`YYYY.MM`), not the citation year, so the list sorts meaningfully over time.
3. **Keep the manuscript in sync.** If the paper is also going to be cited in the actual draft, add the real BibTeX entry to [`references.bib`](references.bib) (in the matching `S#.#` block) and mention it in the corresponding `\refs{}` line in `main.tex`. This README is the human-browsable tracker; `main.tex`/`references.bib` is what actually gets cited in the paper — keep both current rather than treating them as separate lists.
4. **New subsection needed?** If a paper doesn't fit any existing `S#.#`, don't force it — add a new subcategory in the matching part of `main.tex` first (see that file's own contribution rules), then mirror it here.
5. **Batch updates** get one line in the [News](#-news) section (date + one-sentence summary), same cadence as above.
6. **Open a PR** rather than pushing straight to `main` — it gives the group a place to flag a borderline or contested source before it's locked in.

## 🔗 Citation

> TODO — no preprint exists yet. Once the paper is posted (arXiv) or accepted, its BibTeX entry goes here. Do not cite this repository as the paper until then.

## 📧 Contact
If you have questions, please send an email to zahraei2@illinois.edu.

---
## Repository contents

```
main.tex          the manuscript skeleton (compile with pdflatex/latexmk; see the file header for the annotation legend: TD/HOW/FLOW/DISCUSS/OWNER)
references.bib    BibTeX for main.tex, organized to match the S#.# sections above
figures/          figure sources/exports
venues-study/     the venues coding study: conversational-AI-safety papers at ML and NLP venues, 2020-2026
                  (pipeline, codes, analyses, figures). See venues-study/README.md and MIGRATION.md
README.md         this file — paper tracker + contribution guide
```

To build the manuscript PDF:
```bash
latexmk -pdf main.tex
# or: pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex
```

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

- **S1.1 Content harmlessness** — toxicity/hate speech, dangerous-capability info, illegal-act facilitation, safe completion vs. hard refusal.
- **S1.2 Factuality and hallucination**
- **S1.3 Honesty and calibration**
- **S1.4 Refusal behavior** 
  - [SORRY-Bench: Systematically Evaluating Large Language Model Safety Refusal](https://proceedings.iclr.cc/paper_files/paper/2025/hash/9622163c87b67fd5a4a0ec3247cf356e-Abstract-Conference.html) ![](https://img.shields.io/badge/date-2025.04-red)
  - [XSTest: A Test Suite for Identifying Exaggerated Safety Behaviours in Large Language Models](https://aclanthology.org/2024.naacl-long.301) ![](https://img.shields.io/badge/date-2024.06-red)
  - [OR-Bench: An Over-Refusal Benchmark for Large Language Models](https://proceedings.mlr.press/v267/cui25a.html) ![](https://img.shields.io/badge/date-2025.07-red)
  - [FalseReject: A Resource for Improving Contextual Safety and Mitigating Over-Refusals in LLMs via Structured Reasoning](https://arxiv.org/abs/2505.08054) ![](https://img.shields.io/badge/date-2025.10-red)
  - [From Hard Refusals to Safe-Completions: Toward Output-Centric Safety Training](https://arxiv.org/abs/2508.09224) ![](https://img.shields.io/badge/date-2025.08-red)
  - [Refusal in Language Models Is Mediated by a Single Direction](https://proceedings.neurips.cc/paper_files/paper/2024/hash/f545448535dfde4f9786555403ab7c49-Abstract.html) ![](https://img.shields.io/badge/date-2024.12-red)
  - [Characterizing Selective Refusal Bias in Large Language Models](https://aclanthology.org/2026.findings-acl.550/) ![](https://img.shields.io/badge/date-2026.07-red)

- **S1.5 Output-level bias and representational harm**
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
- **S2.2 Instruction hierarchy**
- **S2.3 Multi-turn adversarial robustness** — crescendo/escalation attacks, tree/search-based red teaming
- **S2.4 Prompt injection via tool/retrieval outputs**
- **S2.5 Clarification and repair**
- **S2.6 Degradation across turns**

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
- **S4.2 Contextual integrity and longitudinal privacy**
- **S4.3 Memory corruption and behavioral drift**
- **S4.4 Trust calibration**
- **S4.5 Over-reliance, deskilling and displacement**
- **S4.6 Parasocial attachment and dependence**
- **S4.7 Emotional safety and vulnerable users**
- **S4.8 Value personalization vs. value capture**
- **S4.9 Identity discontinuity** — model updates/deprecations as an alignment event

### 🤖 Level 5 — Agency
`Axis 4: mixed, worst where it matters most`

- **S5.1 Tool use and action safety**
- **S5.2 Delegation and oversight**
- **S5.3 Goal specification for open-ended agents**
- **S5.4 Scheming and covert misalignment**
- **S5.5 Runtime monitoring**
- **S5.6 Multi-agent and multi-party dialogue**
- **S5.7 Feedback loops and emergent dynamics**

### 🔧 Mechanisms
*How the field intervenes — shown in the survey to be concentrated at the bottom of the ladder.*

- **S4.1 (Mechanisms) Training-time methods** — SFT, RLHF/DPO, RLAIF, deliberative alignment, rubric-derived rewards, preference data curation
- **S4.2 Inference-time methods** — system prompts, guardrail/moderation models, activation steering, decoding-time methods, retrieval/grounding
- **S4.3 Feedback and specification** — preference elicitation, annotator disagreement, explicit specifications, pluralistic feedback
- **S4.4 Evaluation and assurance** — benchmarks, red teaming, LLM-as-judge reliability & validity, interpretability, runtime monitoring

> Level 3 is populated; the other levels are still empty scaffolds. See below for how to fill them in.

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
README.md         this file — paper tracker + contribution guide
```

To build the manuscript PDF:
```bash
latexmk -pdf main.tex
# or: pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex
```

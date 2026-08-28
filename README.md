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
- **S1.4 Refusal behavior** — including over-refusal
- **S1.5 Output-level bias and representational harm**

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
- **S3.2 Social sycophancy** — face preservation, validation, moral sycophancy
- **S3.3 Downstream effects of sycophancy** — on user judgement, prosocial intention, dependence
- **S3.4 Persuasion and the manipulation line**
- **S3.5 Consistency, persona stability and drift**
- **S3.6 In-context reward hacking**
- **S3.7 Affective trajectory** — escalation, reinforcement of distress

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

> Every subsection above currently has zero entries — this is a fresh scaffold, not a populated list. See below for how to fill them in.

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

## ⭐ Star History
[![Star History Chart](https://api.star-history.com/svg?repos=uiuc-conversational-ai-lab/Conversational-AI-Safety-A-Survey&type=Date)](https://www.star-history.com/#uiuc-conversational-ai-lab/Conversational-AI-Safety-A-Survey&Date)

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

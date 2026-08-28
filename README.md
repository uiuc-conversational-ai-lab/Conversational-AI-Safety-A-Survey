# Conversational AI Safety: A Survey

Working repository for **"Alignment and safety of conversational AI"** — a
review article targeted at *Nature Reviews Computing*, from the UIUC
Conversational AI Lab.

The paper organizes the field around a five-level ladder of conversational
alignment:

```
utterance -> interaction -> trajectory -> relationship -> agency
```

The central diagnosis is that our alignment tooling (training methods,
guardrails, benchmarks) was built for the bottom of this ladder, so
assurance is strongest where stakes are lowest, and weakest where they're
rising. `main.tex` is the working skeleton — annotated with what to write,
how to write it, and who owns it — that the paper gets drafted into.

## Repository layout

```
main.tex          the paper skeleton (single-file draft, see below)
references.bib    shared bibliography, cited from main.tex
figures/          figure source files / exports (empty for now)
README.md         this file
```

We're keeping this as a single `main.tex` rather than splitting into a
`sections/` directory, because the skeleton's structure (owners, TODOs,
subcategory checklists) is easiest to track in one file while it's still
being scaffolded. If the group wants to split it once prose is being
drafted in earnest, raise it as a `\DISCUSS{}`.

## Compiling

Requires a standard TeX distribution (TeX Live / MacTeX) with `latexmk`,
or just `pdflatex` + `bibtex`.

```bash
# one-shot, handles the bibliography pass automatically
latexmk -pdf main.tex

# or manually:
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

`main.tex` uses the `lineno` package (Nature Reviews requires numbered
lines) and colored annotation boxes that are meant to stay in the working
draft — they are not accidental debug output.

## Reading the annotations

The skeleton is self-documenting at the top of `main.tex`, repeated here:

| Command | Color | Meaning |
|---|---|---|
| `\TD{...}` | red | A TODO: something to research, decide, or draft. |
| `\HOW{...}` | blue | How to write that part — voice, moves, required content. |
| `\FLOW{...}` | teal | How the part connects to what comes before/after it. |
| `\DISCUSS{...}` | orange | An open decision for the group, not yet resolved. |
| `\OWNER{Name}` | violet | Who leads that section or subsection. |
| `\ax{...}` | grey | An axis tag |
| `\SUBCAT{n}{name}` | — | A numbered subcategory the section owner must cover. |
| `\refs{...}` | grey, small | Candidate references for that specific subcategory. |

**The four axes** (defined in the `POSITIONING` block near the top of
`main.tex`):
1. **Levels** — the five-rung ladder, the spine of Section 3.
2. **Failure modes** — sycophancy, deception, manipulation, privacy, bias,
   reward hacking, robustness, value misgeneralization. Cross-cutting, not
   its own section.
3. **Interventions** — training-time, inference-time, feedback/spec,
   evaluation. The spine of Section 4.
4. **Verifiability** — the through-line: does the property being discussed
   have a ground truth or not. Tagged on every level.

## Ground rules (from the skeleton header — read before editing)

* **Fill subcategories with bullets and candidate references first.**
  Prose is a later pass.
* If you disagree with the frame, add a `\DISCUSS{}`, don't silently
  rewrite it.


## Section ownership

| Section | Owner |
|---|---|
| Abstract, Positioning, Introduction, Foundations, Conclusion | Pardis |
| 3.1 Utterance level | Amruta |
| 3.2 Interaction level | Vira |
| 3.3 Trajectory level | Beyza |
| 3.4 Relationship level | Vardhan |
| 3.5 Agency level | Janvijay |
| 4.1–4.2 Training-time / inference-time methods | Pardis |
| 4.3–4.4 Feedback & specification / Evaluation & assurance / Boxes | Parisa |


## Git workflow

The repo currently has no history — this commit is the initial scaffold.
Suggested workflow going forward:

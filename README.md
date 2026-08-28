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
| `\ax{...}` | grey | An axis tag (see below). |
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

* Do not draft full prose until the `POSITIONING` block (Claims 1–3) is
  signed off by the group.
* Keep the five-level spine and the three claims consistent everywhere —
  don't rename levels or reword claims locally.
* **Fill subcategories with bullets and candidate references first.**
  Prose is a later pass.
* If you disagree with the frame, add a `\DISCUSS{}`, don't silently
  rewrite it.

## How to add a survey / reference for the paper

This is the main thing most contributors will do: adding literature to a
subcategory you're covering.

1. **Find your subcategory.** Search `main.tex` for your section owner
   (`\OWNER{YourName}`) or for the subcategory number (e.g. `S3.3.2`).
   Every subsection of Section 3 and 4 is broken into `\SUBCAT{n}{name}`
   items — that's the checklist you're covering.

2. **Drop the reference in as a candidate first.** Each subcategory has
   (or should have) a `\refs{...}` line right after its `\TD{...}`. Add
   your finding there as a short author/year/venue mention, e.g.:

   ```latex
   \SUBCAT{3.3.4}{Persuasion and the manipulation line}. \TD{...}
   \refs{Liu et al. 2025 PersuSafety, COLM; <your new finding here>.}
   ```

   This is intentionally lightweight — it's a running list for the group
   to scan, not a formatted citation yet.

3. **Add the real BibTeX entry to `references.bib`.** Get it from the
   source (Google Scholar "Cite → BibTeX", the ACL Anthology page, arXiv's
   "Export citation → BibTeX", or the publisher page) — don't hand-type
   fields from memory, copy them so year/venue/DOI are right. Use a
   citekey of the form `firstauthorlastnameYEARkeyword` (e.g.
   `sharma2023understanding`). `references.bib` has a template entry and
   is pre-organized into blocks matching the subcategories in `main.tex`
   — drop your entry into the matching block.

4. **When you're ready to write prose** (not before — see ground rules
   above), replace the `\refs{...}` mention with an actual `\cite{yourkey}`
   inline in the text you draft.

5. **Compile and check** the reference resolves (see *Compiling* above —
   run `bibtex`/`latexmk` so the citation isn't left as `[?]`).

6. **If a subcategory is missing entirely**, add a new `\SUBCAT{n}{name}`
   line in the right subsection rather than cramming it into an existing
   one — the numbering just needs to stay unique within its subsection
   (e.g. the next free `3.3.x`).

If you're not sure a source belongs in the paper at all (contested
finding, preprint-only, adjacent-but-not-quite-on-topic), flag it with
`\DISCUSS{}` next to the `\refs{}` line instead of silently deciding
either way.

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
| 4.3–4.4 Feedback & specification / Evaluation & assurance | Parisa |
| Boxes A, B, C | Parisa |
| Outlook desiderata, Fig. 2 shading | Everyone |

Lines marked `{PARISA can help here}` in `main.tex` flag subcategories
where the section owner may want a second pass from Parisa (HCI,
psychology, and social-impact framing).

## Git workflow

The repo currently has no history — this commit is the initial scaffold.
Suggested workflow going forward:

* Work on a branch per contribution, e.g. `beyza/sycophancy-refs` or
  `parisa/eval-section`, rather than committing straight to `main`.
* Open a PR even for reference-only additions — it gives the group a
  place to `\DISCUSS{}` a borderline source before it's locked in.
* Keep commits scoped (e.g. "add refs for S3.3.4 persuasion" rather than
  one giant commit touching every section) so changes are easy to review.

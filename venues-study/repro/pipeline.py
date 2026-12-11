"""The pipeline: every step, in order, with what it reads and what it writes.

This is a description of the study, not a second implementation of it. Each step
names a script in scripts/ and the files it produces, so the module can say what is
built, what is stale and what to run next without knowing how any step works.

Five stages, as the README and INSTRUCTIONS_ML.md number them:

  1  Database      every accepted paper of every venue-year in scope, with abstracts
  2  Screening     keyword prefilter, then CORE / PARTIAL / OUT per paper, plus the
                   recall audit that measures what the prefilter missed
  3  Coding        two independent coding passes over CORE+PARTIAL, then a third pass
                   over every disagreement on level, type or span
  4  Agreement     the 200-paper human agreement sample and its blind panels
  5  Analysis      A-I per family and label set, the figures, and results_coding.md

Steps whose `kind` is "llm" send paid requests to a model and are never run by
`repro run`: they need a model id, a reachable endpoint and a human watching the
stop rule. `repro plan` prints their recipe instead. Steps whose kind is "human"
wait on a person.
"""
import dataclasses
import datetime
import hashlib
import json

from repro import scope, REPRO_STATE, ROOT


@dataclasses.dataclass(frozen=True)
class Step:
    id: str
    stage: int
    title: str
    kind: str                      # download | build | llm | human | check
    script: str = None             # a file in scripts/
    args: tuple = ()               # argv after the script name
    inputs: tuple = ()             # repo-relative paths
    outputs: tuple = ()            # repo-relative paths
    after: tuple = ()              # step ids that must come first
    family: str = None             # ml | nlp | both
    costs_money: bool = False
    note: str = ""
    recipe: tuple = ()             # for llm/human steps: the commands, in order

    @property
    def runnable(self):
        return self.kind in ("download", "build", "check") and self.script is not None

    def command(self, python="python"):
        if not self.script:
            return None
        return [python, f"scripts/{self.script}", *self.args]


def _steps():
    sc = scope.load()
    py = sc.partial_year
    pmlr = [f"data/raw/pmlr/v{v}.bib" for v in sorted(sc.pmlr_volumes())]
    jmlr = [f"data/raw/jmlr/index-v{v}.html" for v in sorted(sc.jmlr_volumes())]
    # Only the partial year's exports ship without abstracts; earlier years carry them.
    abstract_years = [(v, py) for v in ("iclr", "neurips")] if py else []

    S = []
    add = S.append

    # ---- Stage 1: the database of accepted papers ----------------------------
    add(Step("download.virtual", 1, "Conference accepted-paper exports (NeurIPS, ICML, ICLR)",
             "download", "download_virtual.py", family="ml",
             outputs=("data/raw/virtual/MANIFEST.jsonl",),
             note="One JSON per venue-year from <venue>.cc. ICML's is only used for the "
                  "position-paper track; its papers come from PMLR."))
    for venue, year in abstract_years:
        add(Step(f"download.abstracts.{venue}", 1,
                 f"{sc.venue(venue).name} {year} abstracts, page by page",
                 "download", "fetch_virtual_abstracts.py", args=(venue, str(year)),
                 family="ml", after=("download.virtual",),
                 outputs=(f"data/raw/virtual_pages/{venue}-{year}.jsonl",),
                 note=f"The {year} exports carry no abstracts, so each paper's own page is read. "
                      "Resumable: already-fetched ids are skipped."))
    add(Step("download.pmlr", 1, "PMLR volume bibliographies (ICML)",
             "download", "download_pmlr.py", family="ml", outputs=tuple(pmlr),
             note="Checked against data/raw/pmlr/SHA256SUMS: a volume whose bytes changed "
                  "since 2026-11-24 is reported, never overwritten."))
    add(Step("download.jmlr", 1, "JMLR volume indexes and abstract pages",
             "download", "download_jmlr.py", family="ml", outputs=tuple(jmlr)))
    add(Step("download.tmlr", 1, "TMLR accepted papers from OpenReview",
             "download", "download_tmlr_openreview.py", family="ml",
             outputs=("data/raw/tmlr/openreview-tmlr.jsonl",),
             note="Read-only OpenReview calls with the owner's account (OPENREVIEW_USERNAME / "
                  "OPENREVIEW_PASSWORD). download_tmlr_openalex.py is the fallback source."))
    add(Step("download.neurips_dnb2021", 1, "NeurIPS 2021 Datasets & Benchmarks",
             "download", "download_neurips_dnb2021.py", family="ml",
             outputs=("data/raw/neurips_dnb2021/abs.jsonl",),
             note="The one venue-year absent from the virtual exports; it has its own "
                  "proceedings site."))
    add(Step("build.conferences", 1, "Conference papers into one table",
             "build", "build_conferences.py", family="ml",
             after=("download.virtual",) + tuple(f"download.abstracts.{v}" for v, _ in abstract_years),
             inputs=("data/raw/virtual/MANIFEST.jsonl",),
             outputs=("data/interim/conferences.parquet", "data/interim/conferences_excluded.csv",
                      "data/interim/icml_virtual_tracks.parquet")))
    add(Step("build.icml", 1, "ICML papers from PMLR",
             "build", "build_icml.py", family="ml",
             after=("download.pmlr", "build.conferences"),
             inputs=tuple(pmlr) + ("data/interim/icml_virtual_tracks.parquet",),
             outputs=("data/interim/icml.parquet",)))
    add(Step("build.journals", 1, "JMLR, TMLR and NeurIPS 2021 D&B",
             "build", "build_journals.py", family="ml",
             after=("download.jmlr", "download.tmlr", "download.neurips_dnb2021"),
             outputs=("data/interim/jmlr.parquet", "data/interim/tmlr.parquet",
                      "data/interim/neurips_dnb2021.parquet")))
    add(Step("build.database", 1, "The ML papers table, counts and checks",
             "build", "build_database.py", family="ml",
             after=("build.conferences", "build.icml", "build.journals"),
             outputs=("data/db/papers.parquet", "counts.csv", "data/db/checks.json"),
             note="counts.csv compares our count per venue-year-track against the official "
                  "number in official_counts.csv. A new year needs its official count added "
                  "there by hand, with its source."))

    # ---- Stage 1b: the NLP venue family --------------------------------------
    add(Step("download.anthology", 1, "ACL Anthology collections (ACL, EMNLP, NAACL, EACL)",
             "download", "download_acl_anthology.py", family="nlp",
             outputs=("data/raw/acl_anthology/MANIFEST.jsonl",),
             note="A collection that 404s is recorded in data/raw/acl_anthology/MISSING, "
                  "never invented: NAACL and EACL do not run every year."))
    add(Step("build.nlp", 1, "The NLP papers table, counts and checks",
             "build", "build_nlp.py", family="nlp", after=("download.anthology",),
             outputs=("data/db/papers_nlp.parquet", "counts_nlp.csv", "data/db/checks_nlp.json")))

    # ---- Stage 2: screening --------------------------------------------------
    add(Step("prompt.screen", 2, "Build the screening prompt from the instructions",
             "build", "make_screen_prompt.py", family="both",
             inputs=("INSTRUCTIONS_ML.md",),
             outputs=("prompts/screen_ml_v1.txt",),
             note="Refuses to overwrite an existing prompt with different content: the "
                  "screening rules R1-R32 are frozen. v1b adds one output instruction."))
    add(Step("prefilter.ml", 2, "Keyword prefilter over the ML papers",
             "build", "prefilter.py", family="ml", after=("build.database",),
             inputs=("data/db/papers.parquet", "prompts/keywords_v2.txt"),
             outputs=("data/db/prefilter.parquet", "data/db/prefilter_summary.csv")))
    add(Step("prefilter.nlp", 2, "Keyword prefilter over the NLP papers",
             "build", "prefilter.py", family="nlp", after=("build.nlp",),
             args=("--papers", "data/db/papers_nlp.parquet", "--prefix", "prefilter_nlp"),
             inputs=("data/db/papers_nlp.parquet", "prompts/keywords_v2.txt"),
             outputs=("data/db/prefilter_nlp.parquet", "data/db/prefilter_nlp_summary.csv")))
    add(Step("recall.sample", 2, "Draw the recall-audit sample of non-matching papers",
             "build", "recall_audit_sample.py", family="ml", after=("prefilter.ml",),
             outputs=("data/db/recall_audit_sample.csv",),
             note="1,000 non-matches, stratified by venue, seed 20261124. The prefilter is the "
                  "only reason a paper is never screened, so its recall has to be measured."))
    add(Step("screen.ml", 2, "Screen the ML keyword matches and the audit sample", "llm",
             family="ml", after=("prefilter.ml", "recall.sample", "prompt.screen"),
             costs_money=True, outputs=tuple(f"runs/{r}/parsed.jsonl"
                                             for r in sc.runs_for("ml", "screening")),
             recipe=("python scripts/screen.py prepare --run <name> --set matches|audit "
                     "--backend openai --model <model id> --prompt screen_ml_v1b.txt",
                     "python scripts/check_endpoint.py",
                     "python scripts/screen.py run      --run <name> --confirm",
                     "python scripts/screen.py validate --run <name>",
                     "python scripts/screen.py retry    --run <name>   # at most once",
                     "python scripts/screen.py run      --run <name> --confirm",
                     "python scripts/screen.py validate --run <name>"),
             note="20 papers per request. Stop rule: validate exits non-zero if over 2% of "
                  "requests still fail after the single retry."))
    add(Step("screen.nlp", 2, "Screen the NLP keyword matches and the audit sample", "llm",
             family="nlp", after=("prefilter.nlp", "prompt.screen"), costs_money=True,
             outputs=tuple(f"runs/{r}/parsed.jsonl" for r in sc.runs_for("nlp", "screening")),
             recipe=("python scripts/screen.py prepare --run <name> --set matches|audit "
                     "--papers data/db/papers_nlp.parquet --prefilter data/db/prefilter_nlp.parquet "
                     "--backend openai --model <model id> --prompt screen_ml_v1b.txt",
                     "# then run / validate / retry / validate, as for ML"),
             note="The same frozen prompt and rules as ML, so the two families stay comparable."))
    add(Step("build.screening.ml", 2, "The ML screening table",
             "build", "build_screening.py", family="ml", after=("screen.ml",),
             outputs=("data/db/screening.parquet", "data/db/screening.csv",
                      "data/db/screening_summary.csv"),
             note="Default runs come from [runs.ml] in config/scope.toml."))
    add(Step("build.screening.nlp", 2, "The NLP screening table",
             "build", "build_screening.py", args=("--family", "nlp"),
             family="nlp", after=("screen.nlp",),
             outputs=("data/db/screening_nlp.parquet", "data/db/screening_nlp.csv",
                      "data/db/screening_nlp_summary.csv")))
    add(Step("recall.audit", 2, "Prefilter recall per family",
             "build", "recall_audit.py", family="both",
             after=("build.screening.ml", "build.screening.nlp"),
             outputs=("data/db/recall_audit.csv",),
             note="Scoped to the years each family's audit sample covers. The ML sample was "
                  "drawn from 2024-2026 only, so 2020-2023 recall is reported as unmeasured."))

    # ---- Stage 3: coding -----------------------------------------------------
    add(Step("prompt.code", 3, "Build the coding prompt and schema from the instructions",
             "build", "make_code_prompt.py", args=("--version", "v2"), family="both",
             inputs=("INSTRUCTIONS_ML.md",),
             outputs=("prompts/code_ml_v2.txt", "schemas/code_v2.json"),
             note="Section 6 is copied word for word and the topic enum is extracted in the "
                  "same run, so prompt and validator cannot drift apart. sha256 4c2bb4a4..."))
    for fam in ("ml", "nlp"):
        add(Step(f"coding.{fam}", 3, f"Code the {fam.upper()} CORE+PARTIAL papers twice", "llm",
                 family=fam, after=(f"build.screening.{fam}", "prompt.code"), costs_money=True,
                 outputs=tuple(f"runs/{r}/parsed.jsonl"
                               for r in sc.runs_for(fam, "coding_a") + sc.runs_for(fam, "coding_b")),
                 recipe=(f"python scripts/coding.py prepare --run <A> --pass A --set core_partial "
                         f"--model <id> --effort medium --prompt code_ml_v2.txt"
                         + ("" if fam == "ml" else " --papers data/db/papers_nlp.parquet "
                                                   "--screening data/db/screening_nlp.parquet")
                         + " --exclude-coded",
                         "python scripts/coding.py prepare --run <B> --pass B ... --same-as <A>",
                         "python scripts/coding.py run      --run <A> --confirm --workers 8",
                         "python scripts/coding.py validate --run <A>",
                         "python scripts/coding.py retry    --run <A>   # at most once",
                         "python scripts/coding.py cost     --run <A>",
                         "# then the same four for <B>"),
                 note="One paper per request, title and abstract only. Passes A and B put the "
                      "papers in different orders, from a hash of paper_id with the pass letter. "
                      "--exclude-coded skips papers already coded, which is how a new year's "
                      "papers are added without recoding the rest."))
        add(Step(f"build.codes.{fam}", 3, f"Merge the two {fam.upper()} passes",
                 "build", "build_codes.py", family=fam, after=(f"coding.{fam}",),
                 args=("--pass-a", ",".join(sc.runs_for(fam, "coding_a")),
                       "--pass-b", ",".join(sc.runs_for(fam, "coding_b")))
                      + (() if fam == "ml" else ("--out", "data/db/codes_nlp.parquet")),
                 outputs=((f"data/db/codes.parquet",) if fam == "ml"
                          else ("data/db/codes_nlp.parquet",))
                         + ((f"data/db/codes_agreement.csv",) if fam == "ml"
                            else ("data/db/codes_nlp_agreement.csv",)),
                 note="A field both passes agree on is taken as agreed; where they differ on "
                      "level, type or span the row is flagged and left empty. No tie is broken "
                      "automatically."))
        add(Step(f"adjudicate.{fam}", 3, f"Third pass over the {fam.upper()} disagreements", "llm",
                 family=fam, after=(f"build.codes.{fam}",), costs_money=True,
                 outputs=tuple(f"runs/{r}/parsed.jsonl" for r in sc.runs_for(fam, "adjudication")),
                 recipe=(f"python scripts/adjudicate.py prepare --run <name> --codes "
                         f"{'data/db/codes.parquet' if fam == 'ml' else 'data/db/codes_nlp.parquet'}"
                         + ("" if fam == "ml" else " --papers data/db/papers_nlp.parquet")
                         + " --model <id> --effort medium --exclude-run <earlier third passes>",
                         "python scripts/coding.py run      --run <name> --confirm",
                         "python scripts/coding.py validate --run <name>",
                         f"python scripts/adjudicate.py merge --run <name> --codes "
                         f"{'data/db/codes.parquet' if fam == 'ml' else 'data/db/codes_nlp.parquet'}"),
                 note="Only the in/uncertain papers whose passes differ on level, type or span. "
                      "merge writes final_level / final_type / final_span. Same prompt sha256 "
                      "(b56f937c...) for both families, so they stay comparable."))
    add(Step("build.codes_all", 3, "One family-tagged codes table",
             "build", "build_codes_all.py", family="both",
             after=("adjudicate.ml", "adjudicate.nlp"),
             outputs=("data/db/codes_all.parquet", "data/db/codes_all_summary.csv"),
             note="Concatenate and tag only; nothing is recoded. Stops rather than lose or "
                  "double-count a paper."))
    add(Step("check.coding", 3, "The 31 invariants of the finished coding step",
             "check", "check_coding.py", family="both", after=("build.codes_all",),
             outputs=("data/db/checks_coding.json",),
             note="Coverage, both passes, finality, identity, families, one prompt, responses. "
                  "Exit 1 if any check fails. Re-run after every rebuild."))

    # ---- Stage 4: the human agreement study ----------------------------------
    add(Step("sample.agreement", 4, "Draw the agreement sample and build the blind panels",
             "build", "sample_agreement.py", family="ml", after=("check.coding",),
             outputs=("annotation/sample_200.csv", "annotation/calibration_20.csv",
                      "annotation/sample_summary.md"),
             note="Section 8's stratified design, one seed, so the draw is auditable. The "
                  "panels are blind by construction and are not committed."))
    add(Step("annotate", 4, "Five annotators code the 200 papers", "human",
             family="ml", after=("sample.agreement",),
             recipe=("Send each annotator annotation/panel_annotator_<n>.html (built by the "
                     "step above; one file, runs offline, answers in that browser's localStorage).",
                     "Collect each Export CSV into annotation/returned/.",
                     "Then compute Section 8's kappas - no script for this yet."),
             note="Section 8's kappas cannot be computed until the panels come back. This is "
                  "the step the study is waiting on."))

    # ---- Stage 5: analysis, figures, write-up --------------------------------
    for fam in ("ml", "nlp"):
        for label_set in ("core", "core_partial"):
            add(Step(f"analyze.{fam}.{label_set}", 5,
                     f"Analyses A-I, {fam.upper()}, {label_set.replace('_', '+').upper()}",
                     "build", "analyze.py", args=("--family", fam, "--set", label_set),
                     family=fam, after=(f"build.codes.{fam}", "recall.audit"),
                     outputs=(f"data/db/analysis/{fam}_{label_set}/A_growth_year.csv",),
                     note="CORE is the headline and CORE+PARTIAL the robustness check "
                          "(Section 9); each writes its own directory so neither overwrites "
                          "the other. Every share carries a 95% Wilson interval."))
    add(Step("plot.trends", 5, "The nine figures, ML and NLP side by side",
             "build", "plot_trends.py", family="both",
             after=("analyze.ml.core", "analyze.nlp.core"),
             outputs=("data/db/figures/trends.pdf", "data/db/figures/growth.png"),
             note="PNG and PDF per trend, plus trends.pdf with each plot above its table. "
                  "Fixed colour per category across figures, each series also given its own "
                  "marker shape."))
    add(Step("build.results", 5, "results_coding.md, the write-up",
             "build", "build_results_md.py", family="both",
             after=("plot.trends", "check.coding"),
             outputs=("results_coding.md",),
             note="Every number is read from the committed tables at run time, so the report "
                  "cannot drift from them."))
    return tuple(S)


STEPS = _steps()
BY_ID = {s.id: s for s in STEPS}
STAGES = {1: "Database", 2: "Screening", 3: "Coding", 4: "Agreement", 5: "Analysis"}


def select(stage=None, family=None, from_id=None, only=None):
    """Steps in declared order, narrowed. `from_id` keeps it and everything after."""
    out = list(STEPS)
    if only:
        want = set(only.split(","))
        unknown = want - set(BY_ID)
        if unknown:
            raise KeyError(f"no such step: {', '.join(sorted(unknown))}")
        return [s for s in out if s.id in want]
    if from_id is not None:
        if from_id not in BY_ID:
            raise KeyError(f"no such step: {from_id}")
        start = [s.id for s in out].index(from_id)
        out = out[start:]
    if stage is not None:
        out = [s for s in out if s.stage == stage]
    if family is not None:
        out = [s for s in out if s.family in (family, "both", None)]
    return out


# ============================================================================
# State: what is built, and what is older than the thing it was built from
# ============================================================================
"""What is built, and what is older than the thing it was built from.

Staleness is answered two ways, and the answer says which was used:

  stale    content-based, and trustworthy. When a step is run through `repro run`,
           the sha256 of each of its inputs is recorded in runs/repro/state.json.
           A later run compares digests, so it knows a real change from a touch.
  stale?   modification-time based, and only a hint. Used when there is no recorded
           digest for the step - which is the case for every table built before this
           module existed. In a fresh git checkout every file gets the checkout time,
           so mtime ordering there means nothing; treat `stale?` as "worth a look",
           never as "must rebuild".

The checks that actually guarantee correctness are data/db/checks*.json and
scripts/check_coding.py, which compare the tables against each other rather than
against the clock. `repro verify` runs those."""
MISSING, STALE, MAYBE_STALE, OK, MANUAL = "missing", "stale", "stale?", "ok", "manual"
MANIFEST = REPRO_STATE / "state.json"


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def load_manifest():
    if not MANIFEST.exists():
        return {}
    try:
        return json.loads(MANIFEST.read_text())
    except json.JSONDecodeError:
        return {}


def record(step):
    """Note the digests of a step's inputs, after it ran successfully."""
    man = load_manifest()
    man[step.id] = {
        "ran_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "inputs": {rel: _sha256(ROOT / rel) for rel in _input_paths(step)
                   if (ROOT / rel).exists()},
    }
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(man, indent=2, sort_keys=True) + "\n")
    return man[step.id]


def _input_paths(step):
    """A step's declared inputs plus the outputs of the steps it comes after."""
    return list(step.inputs) + [o for dep in step.after
                                for o in BY_ID[dep].outputs]


@dataclasses.dataclass
class StepState:
    step: Step
    status: str
    present: int = 0
    total: int = 0
    reason: str = ""

    @property
    def symbol(self):
        return self.status


def _mtime(rel):
    p = ROOT / rel
    return p.stat().st_mtime if p.exists() else None


def evaluate(steps=None):
    """StepState per step, in declared order."""
    steps = list(steps if steps is not None else STEPS)
    man = load_manifest()
    out = []

    for step in steps:
        mt = {o: _mtime(o) for o in step.outputs}
        present = [o for o, m in mt.items() if m is not None]
        total = len(mt)

        # Paid model runs and human steps are not this module's to judge.
        if step.kind in ("llm", "human") or not step.outputs:
            out.append(StepState(step, MANUAL, len(present), total,
                                 reason=(f"{len(present)} of {total} run directories present"
                                         if total else "needs a person")))
            continue

        if not present:
            out.append(StepState(step, MISSING, 0, total, reason="no output on disk"))
            continue
        if len(present) < total:
            absent = [o for o in mt if mt[o] is None]
            out.append(StepState(step, MISSING, len(present), total,
                                 reason=f"missing {absent[0]}"
                                        + (f" and {len(absent) - 1} more" if len(absent) > 1 else "")))
            continue

        recorded = man.get(step.id, {}).get("inputs")
        if recorded is not None:
            changed = [rel for rel, digest in recorded.items()
                       if (ROOT / rel).exists() and _sha256(ROOT / rel) != digest]
            gone = [rel for rel in recorded if not (ROOT / rel).exists()]
            added = [rel for rel in _input_paths(step)
                     if rel not in recorded and (ROOT / rel).exists()]
            if changed or gone or added:
                first = (changed or gone or added)[0]
                what = ("changed" if changed else "is gone" if gone else "is new")
                more = len(changed) + len(gone) + len(added) - 1
                out.append(StepState(step, STALE, len(present), total,
                                     reason=f"{first} {what}"
                                            + (f" and {more} more" if more else "")))
            else:
                out.append(StepState(step, OK, len(present), total))
            continue

        # No recorded digests: fall back to mtime, and say so by using `stale?`.
        oldest = min(m for m in mt.values() if m is not None)
        newest, newest_name = None, ""
        for rel in _input_paths(step):
            m = _mtime(rel)
            if m is not None and (newest is None or m > newest):
                newest, newest_name = m, rel
        if newest is not None and newest > oldest:
            out.append(StepState(step, MAYBE_STALE, len(present), total,
                                 reason=f"{newest_name} has a newer mtime (not checked by content)"))
        else:
            out.append(StepState(step, OK, len(present), total))

    return out


def needs_running(states):
    """The runnable steps a rebuild would touch.

    `stale?` is excluded: an mtime hint is not enough reason to rebuild a committed
    table. Name the step with `repro run --only <id>` to force it.
    """
    return [s.step for s in states if s.step.runnable and s.status in (MISSING, STALE)]

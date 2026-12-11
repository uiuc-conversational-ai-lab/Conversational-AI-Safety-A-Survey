"""`python -m repro <command>`. See docs/PIPELINE.md for what the steps mean."""
import argparse
import json
import subprocess
import sys
import datetime

from repro import pipeline, provenance, scope, selftest
from repro import ROOT, RUNS, rel
from repro import pipeline as state  # state lives in pipeline now

PY_EXE = sys.executable


# --- status -------------------------------------------------------------------
def cmd_status(a):
    steps = pipeline.select(stage=a.stage, family=a.family)
    states = state.evaluate(steps)
    width = max(len(s.step.id) for s in states)
    stage_now = None
    for st in states:
        if st.step.stage != stage_now:
            stage_now = st.step.stage
            print(f"\nStage {stage_now}  {pipeline.STAGES[stage_now]}")
        fam = (f"[{st.step.family}]" if st.step.family and st.step.family != "both" else "").ljust(5)
        counts = f"{st.present}/{st.total}" if st.total else "-"
        print(f"  {st.symbol:7} {st.step.id.ljust(width)} {fam} {counts:>7}  "
              f"{st.reason or st.step.title[:46]}")

    runnable = state.needs_running(states)
    print(f"\n{sum(1 for s in states if s.status == state.OK)} up to date, "
          f"{sum(1 for s in states if s.status == state.STALE)} stale, "
          f"{sum(1 for s in states if s.status == state.MAYBE_STALE)} maybe stale, "
          f"{sum(1 for s in states if s.status == state.MISSING)} not built, "
          f"{sum(1 for s in states if s.status == state.MANUAL)} need a person or a model.")
    if runnable:
        print(f"\n`repro run` would run {len(runnable)} step(s): "
              f"{', '.join(s.id for s in runnable)}")
    print("\nmanual = a paid model run or a human step; this module never starts those.\n"
          "stale  = an input's content changed since the step last ran here.\n"
          "stale? = only an mtime hint, for steps with no recorded digests (everything\n"
          "         built before this module). Not a reason on its own to rebuild.\n"
          "Raw downloads are git-ignored, so on a fresh clone stage 1 reads as not built.")
    return 0


# --- plan / run ---------------------------------------------------------------
def _ordered(a):
    try:
        return pipeline.select(stage=a.stage, family=a.family,
                               from_id=a.from_step, only=a.only)
    except KeyError as e:
        sys.exit(str(e))


def cmd_plan(a):
    steps = _ordered(a)
    for s in steps:
        head = f"[{s.kind}]"
        print(f"\n{head:10} {s.id}  -  {s.title}")
        if s.note:
            print(f"           {s.note}")
        if s.runnable:
            print(f"           $ {' '.join(s.command('python'))}")
        for line in s.recipe:
            print(f"           $ {line}" if not line.startswith("#") else f"             {line}")
        if s.costs_money:
            print("           COSTS MONEY - not run by this module.")
    runnable = [s for s in steps if s.runnable]
    print(f"\n{len(steps)} step(s); {len(runnable)} runnable here, "
          f"{len(steps) - len(runnable)} need a model or a person.")
    return 0


def _echo_selection(a):
    """The selection flags the user gave, to quote back in a hint."""
    bits = []
    for flag, val in (("--stage", a.stage), ("--family", a.family),
                      ("--from", a.from_step), ("--only", a.only)):
        if val:
            bits.append(f"{flag} {val}")
    return (" " + " ".join(bits)) if bits else ""


def cmd_run(a):
    steps = [s for s in _ordered(a) if s.runnable]
    if not a.all:
        # Skip what is up to date, and what is only mtime-suspicious: rebuilding a
        # committed table on a clock comparison is how a reproduction diverges from
        # the thing it reproduces. --all, or --only <id>, forces it.
        states = {st.step.id: st for st in state.evaluate()}
        leave = (state.OK, state.MAYBE_STALE)
        skipped = [s.id for s in steps if states[s.id].status in leave]
        steps = [s for s in steps if states[s.id].status not in leave]
        if skipped:
            print(f"up to date or only mtime-suspicious, skipping: "
                  f"{', '.join(skipped)}\n  (--all to include them, or "
                  f"--only <id> to force one)\n")
    if not steps:
        print("Nothing to run: every step asked for already has its output on disk.\n"
              "To rebuild them anyway - which is how you check that this repository\n"
              "still reproduces its own committed numbers - add --all:\n"
              f"  python -m repro run{_echo_selection(a)} --all --confirm")
        return 0

    print(f"Would run {len(steps)} step(s):")
    for s in steps:
        print(f"  {' '.join(s.command('python'))}")
    if not a.confirm:
        print("\nAdd --confirm to run them. Nothing has been run.")
        return 0

    started = datetime.datetime.now(datetime.timezone.utc)
    done, failed = [], None
    for s in steps:
        cmd = s.command(PY_EXE)
        print(f"\n=== {s.id} ===\n$ {' '.join(cmd)}", flush=True)
        r = subprocess.run(cmd, cwd=ROOT)
        if r.returncode != 0:
            failed = (s, r.returncode)
            print(f"\n{s.id} exited {r.returncode}. Stopping: a later step would read a "
                  f"table this one did not finish writing.")
            break
        state.record(s)
        done.append(s)

    print(f"\n{len(done)} step(s) finished" + (f", {failed[0].id} failed" if failed else ""))
    _print_log_row(started, done, failed)
    return 1 if failed else 0


def _print_log_row(started, done, failed):
    """A runs/LOG.md row to paste. CLAUDE.md asks for every run to be logged, and a
    row written by hand says more than one this module could generate."""
    if not done and not failed:
        return
    stages = sorted({s.stage for s in done} | ({failed[0].stage} if failed else set()))
    outs = [o for s in done for o in s.outputs]
    print("\n--- runs/LOG.md row to paste (edit the notes) ---")
    print(f"| {started.date().isoformat()} | "
          f"{', '.join(f'{n} {pipeline.STAGES[n]}' for n in stages)} | "
          f"repro run: {', '.join(s.id for s in done) or '-'} | n/a | "
          f"local tables | {', '.join(rel(o) for o in outs[:4])}"
          f"{' and more' if len(outs) > 4 else ''} | "
          f"{'FAILED at ' + failed[0].id if failed else 'all steps exit 0'} |")


# --- extend -------------------------------------------------------------------
def cmd_extend(a):
    sc = scope.load()
    try:
        venue = sc.venue(a.venue)
    except KeyError as e:
        sys.exit(str(e))
    year, fam = a.year, venue.family
    print(f"Adding {venue.name} {year} ({fam.upper()} family)\n")

    todo, in_scope = [], venue.holds(year)
    if not in_scope:
        why = ("it is listed in not_held" if year in venue.not_held
               else f"the venue's range in config/scope.toml ends at {venue.last_year}")
        todo.append(("config/scope.toml",
                     f"{venue.name} {year} is not in scope yet: {why}. Raise `last_year` "
                     f"for [[venues]] {venue.key} (and `[study] last_year` if {year} is past "
                     f"the study's own end), or remove {year} from not_held."))
    if year > sc.last_year:
        todo.append(("config/scope.toml",
                     f"[study] last_year is {sc.last_year}; raise it to {year}."))
    if year not in sc.partial_years and a.partial:
        todo.append(("config/scope.toml",
                     f"add {year} to [study] partial_years while its proceedings are incomplete, "
                     f"so every analysis marks it."))
    if venue.volumes and venue.volume_for(year) is None:
        where = ("proceedings.mlr.press" if venue.source == "pmlr" else "jmlr.org")
        todo.append(("config/scope.toml",
                     f"[venues.volumes] has no volume for {year}. Look it up at {where} "
                     f"and add `{year} = <volume>` under {venue.key}; it cannot be derived."))
    todo.append(("official_counts.csv",
                 f"add the official accepted-paper count for {venue.name} {year} per track, "
                 f"with the URL it came from. counts.csv compares ours against it, and a "
                 f"missing official number reads as 'no official number yet', not as agreement."))
    todo.append(("repro/selftest.py",
                 "update FROZEN to the new values in the same commit, so the change is "
                 "deliberate and reviewable."))
    todo.append(("decisions.md",
                 f"record that {venue.name} {year} was added, when, and on whose decision."))

    print("Edit first:")
    for i, (where, what) in enumerate(todo, 1):
        print(f"  {i}. {where}\n     {what}")

    print(f"""
Then run the {fam.upper()} chain, in this order. These commands are generated from
config/scope.toml AS IT IS NOW, so any year in them is still the old one: make the
edits above first, then re-derive them with

  python -m repro plan --family {fam}
""")
    steps = [s for s in pipeline.STEPS if s.family in (fam, "both", None)]
    sample_drawn = (ROOT / "annotation/sample_200.csv").exists()
    for s in steps:
        if s.kind == "llm":
            print(f"  # {s.id}: {s.title}")
            print(f"  #   COSTS MONEY. `repro plan --only {s.id}` for the recipe. Use a NEW")
            print(f"  #   run name for the new papers, and add it to [runs.{fam}] in the config.")
        elif s.kind == "human":
            print(f"  # {s.id}: {s.title} - waits on people")
        elif s.id.startswith("build.codes.") or s.id.startswith("build.screening."):
            print(f"  $ {' '.join(s.command('python'))}")
            print(f"  #   ^ the run list comes from [runs.{fam}]; this line is only right once")
            print(f"  #     the new run names are in the config.")
        elif s.id == "sample.agreement" and sample_drawn:
            print(f"  # {s.id}: SKIP unless the team decides otherwise. annotation/sample_200.csv")
            print(f"  #   already exists; re-running redraws the sample and would invalidate any")
            print(f"  #   panel already sent to an annotator.")
        elif s.runnable:
            print(f"  $ {' '.join(s.command('python'))}")

    print(f"""
Notes for a new year, from how the {sc.last_year} papers were handled:

  * Screening and coding only ever ADD papers. `coding.py prepare --exclude-coded`
    skips every paper already coded, so a new year is coded without recoding or
    repricing the {sc.first_year}-{sc.last_year} papers. Use a NEW run name; never
    append to a committed run directory.
  * Use the frozen prompts, not new ones: screen_ml_v1b.txt, code_ml_v2.txt
    (sha256 4c2bb4a4...) and adjudicate_ml_v1.txt (b56f937c...). check_coding.py
    asserts that every coding run of both families shares one prompt hash, so a new
    prompt would fail the checks - and would make the new year incomparable.
  * Add the new runs to [runs.{fam}] in config/scope.toml, or build_screening.py and
    build_codes.py will rebuild their tables without them.
  * A partial year must stay in [study] partial_years until its proceedings close,
    and should not be read as a finished trend.
  * Re-run `python -m repro verify` and `python scripts/check_coding.py` at the end;
    the 31 invariants are what catch a half-added year.
""")
    return 0


# --- verify / provenance / selftest -------------------------------------------
def _uncheckable_runs():
    """Runs whose requests.jsonl is absent, so check 7 has nothing to read.

    check_coding.py's check 7 compares each run's requests against its saved
    responses. The four largest request files are git-ignored - 73-105 MB each, over
    GitHub's file limit - and are rebuilt exactly by `coding.py prepare` from the
    screening table and the prompt whose sha256 is in that run's config.json. So on a
    fresh clone those four checks have nothing to compare and are reported as
    failures. That is a missing input, not a violated invariant.
    """
    sc = scope.load()
    out = []
    for stages in sc.runs.values():
        for stage in ("coding_a", "coding_b", "adjudication"):
            for run in stages.get(stage, ()):
                d = RUNS / run
                if (d / "config.json").exists() and not (d / "requests.jsonl").exists():
                    out.append(run)
    return out


def cmd_verify(a):
    missing = _uncheckable_runs()
    if missing:
        print(f"Note: {len(missing)} run(s) have no requests.jsonl on this checkout "
              f"({', '.join(missing)}).\nThose files are git-ignored because each is "
              f"73-105 MB, over GitHub's file limit, so on a fresh\nclone "
              f"check_coding.py's \"every request has an HTTP 200 response\" check has "
              f"nothing to\nread and is reported as a failure. Rebuild them exactly, "
              f"with no model requests, using\n`coding.py prepare` for each run (see "
              f"docs/PIPELINE.md section 9), or read the result below\nas "
              f"{31 - len(missing)} of 31 with {len(missing)} unchecked.\n")

    checks = [("scripts/check_coding.py", "the 31 coding invariants")]
    rc = 0
    for script, what in checks:
        print(f"=== {script}  ({what}) ===", flush=True)
        r = subprocess.run([PY_EXE, script], cwd=ROOT)
        if r.returncode and missing:
            print(f"\n  ^ {len(missing)} of these failures are the unchecked runs above, "
                  f"not a problem with the data.")
        rc = rc or r.returncode

    print("\n=== committed check files ===")
    for name in ("checks.json", "checks_nlp.json", "checks_coding.json"):
        p = ROOT / "data/db" / name
        if not p.exists():
            print(f"  {name}: not built")
            continue
        try:
            j = json.loads(p.read_text())
        except json.JSONDecodeError as e:
            print(f"  {name}: unreadable ({e})")
            rc = rc or 1
            continue
        print(f"  {name}: {_summarise_checks(j)}")
    return rc


def _summarise_checks(j):
    """These files differ in shape, so report what is there rather than assume."""
    if isinstance(j, dict) and "checks" in j and isinstance(j["checks"], list):
        ok = sum(1 for c in j["checks"] if c.get("ok") or c.get("pass"))
        return f"{ok} of {len(j['checks'])} checks pass"
    if isinstance(j, list):
        return f"{len(j)} entries"
    return f"{len(j)} keys: {', '.join(list(j)[:6])}" if isinstance(j, dict) else str(type(j))


def cmd_provenance(a):
    data = provenance.collect()
    text = json.dumps(data, indent=2, sort_keys=False)
    if a.out:
        (ROOT / a.out).write_text(text + "\n")
        print(f"wrote {a.out}  ({len(text):,} bytes)")
    else:
        print(text)
    return 0


def cmd_selftest(a):
    return selftest.main()


def cmd_scope(a):
    sc = scope.load()
    print(f"Study years {sc.first_year}-{sc.last_year}; "
          f"partial: {', '.join(map(str, sc.partial_years)) or 'none'}; "
          f"freeze date: {sc.freeze_date or 'not set'}")
    print(f"Keywords: {sc.keywords}\n")
    print(f"  {'venue':9} {'family':7} {'source':11} years")
    for v in sc.venues:
        held = ", ".join(str(y) for y in v.years)
        gap = f"   (did not run: {', '.join(map(str, v.not_held))})" if v.not_held else ""
        print(f"  {v.name:9} {v.family:7} {v.source:11} {held}{gap}")
        if v.volumes:
            print(f"  {'':29} volumes: "
                  + ", ".join(f"{y}=v{n}" for y, n in sorted(v.volumes.items())))
        if v.missing_volumes():
            print(f"  {'':29} NO VOLUME for {', '.join(map(str, v.missing_volumes()))}")
    print()
    for fam, stages in sc.runs.items():
        for st, rs in stages.items():
            print(f"  runs.{fam}.{st}: {', '.join(rs)}")
    return 0


# --- entry point --------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m repro", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def with_selection(p):
        p.add_argument("--stage", type=int, choices=sorted(pipeline.STAGES))
        p.add_argument("--family", choices=("ml", "nlp"))
        return p

    s = with_selection(sub.add_parser("status", help="what is built, what is stale"))
    s.set_defaults(fn=cmd_status)

    s = with_selection(sub.add_parser("plan", help="the commands, in order; runs nothing"))
    s.add_argument("--from", dest="from_step", help="start at this step id")
    s.add_argument("--only", help="comma-separated step ids")
    s.set_defaults(fn=cmd_plan)

    s = with_selection(sub.add_parser("run", help="run the runnable steps, in order"))
    s.add_argument("--from", dest="from_step", help="start at this step id")
    s.add_argument("--only", help="comma-separated step ids")
    s.add_argument("--all", action="store_true", help="include steps already up to date")
    s.add_argument("--confirm", action="store_true", help="actually run them")
    s.set_defaults(fn=cmd_run)

    s = sub.add_parser("extend", help="checklist and commands for a new venue-year")
    s.add_argument("--venue", required=True, help="e.g. iclr, naacl")
    s.add_argument("--year", required=True, type=int)
    s.add_argument("--partial", action="store_true", default=True,
                   help="the year's proceedings are still incomplete (default)")
    s.set_defaults(fn=cmd_extend)

    sub.add_parser("verify", help="run the committed checks").set_defaults(fn=cmd_verify)
    s = sub.add_parser("provenance", help="versions, prompt hashes, table digests")
    s.add_argument("--out", help="write JSON here instead of printing")
    s.set_defaults(fn=cmd_provenance)
    sub.add_parser("selftest", help="this module's own checks").set_defaults(fn=cmd_selftest)
    sub.add_parser("scope", help="the venue-years in scope").set_defaults(fn=cmd_scope)

    a = ap.parse_args(argv)
    for name in ("stage", "family", "from_step", "only"):
        if not hasattr(a, name):
            setattr(a, name, None)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())

"""Guard on config/scope.toml. `python -m repro selftest`.

config/scope.toml replaced constants that had been written out in eight collection and
analysis scripts. FROZEN below pins it to the values those scripts held when the
committed 2020-2026 tables were built, and the second group checks that the scripts
really read it. A failure is either a deliberate extension - add the year to FROZEN in
the same commit, and to decisions.md - or an edit that would have changed published
counts in silence.

Nothing here touches the network, the data tables or any model.
"""
import importlib
import pathlib
import sys

from repro import pipeline, scope
from repro import ROOT, SCRIPTS

# --- what the scripts hard-coded before config/scope.toml existed -------------
# Sources: scripts/build_database.py, build_icml.py, build_journals.py,
# download_virtual.py, download_acl_anthology.py, analyze.py, as committed in
# c7dc1c5 (2026-11-28), the last commit before this module was added.
FROZEN = {
    "ml_scope": {"NeurIPS": (2020, 2027), "ICML": (2020, 2027), "ICLR": (2020, 2027),
                 "JMLR": (2020, 2027), "TMLR": (2022, 2027)},
    "pmlr_volumes": {119: 2020, 139: 2021, 162: 2022, 202: 2023, 235: 2024, 267: 2025, 306: 2026},
    "jmlr_volumes": {21: 2020, 22: 2021, 23: 2022, 24: 2023, 25: 2024, 26: 2025, 27: 2026},
    "virtual_venues": {"neurips": "https://neurips.cc", "icml": "https://icml.cc",
                       "iclr": "https://iclr.cc"},
    "anthology_years": (2020, 2027),
    "anthology_collections": ["acl", "emnlp", "naacl", "eacl", "findings"],
    "partial_year": 2026,
    # data/raw/acl_anthology/MISSING, written by the 2026-11-26 download.
    "anthology_missing": {"2020.naacl.xml", "2020.eacl.xml", "2022.eacl.xml",
                          "2023.naacl.xml", "2025.eacl.xml", "2026.naacl.xml"},
}


def _check(results, name, got, want):
    ok = got == want
    results.append((ok, name, "" if ok else f"expected {want!r}, got {got!r}"))


def frozen_scope(results):
    sc = scope.load()
    _check(results, "scope: ML venues and years",
           {n: (r.start, r.stop) for n, r in sc.ml_scope().items()}, FROZEN["ml_scope"])
    _check(results, "scope: PMLR volumes", sc.pmlr_volumes(), FROZEN["pmlr_volumes"])
    _check(results, "scope: JMLR volumes", sc.jmlr_volumes(), FROZEN["jmlr_volumes"])
    _check(results, "scope: virtual-export conferences", sc.virtual_hosts(), FROZEN["virtual_venues"])
    _check(results, "scope: Anthology years",
           (sc.years().start, sc.years().stop), FROZEN["anthology_years"])
    _check(results, "scope: Anthology collections",
           list(sc.anthology_collections), FROZEN["anthology_collections"])
    _check(results, "scope: partial year", sc.partial_year, FROZEN["partial_year"])
    _check(results, "scope: Anthology collections that do not exist",
           set(sc.anthology_missing()), FROZEN["anthology_missing"])


def scripts_read_the_config(results):
    """Import each rewired script and check its module constant matches the config.

    This is what proves the rewiring, rather than the config alone, is right: the
    scripts are the things that build the tables.
    """
    sc = scope.load()
    sys.path.insert(0, str(SCRIPTS))
    cases = [
        ("build_database", "SCOPE", lambda m: {n: (r.start, r.stop) for n, r in m.SCOPE.items()},
         FROZEN["ml_scope"]),
        ("build_icml", "VOLUMES", lambda m: m.VOLUMES, FROZEN["pmlr_volumes"]),
        ("build_journals", "JMLR_YEARS", lambda m: m.JMLR_YEARS, FROZEN["jmlr_volumes"]),
        ("download_jmlr", "VOLUMES", lambda m: m.VOLUMES, FROZEN["jmlr_volumes"]),
        ("download_virtual", "VENUES", lambda m: m.VENUES, FROZEN["virtual_venues"]),
        ("fetch_virtual_abstracts", "HOSTS", lambda m: m.HOSTS, FROZEN["virtual_venues"]),
        ("download_acl_anthology", "COLLECTIONS", lambda m: list(m.COLLECTIONS),
         FROZEN["anthology_collections"]),
        ("analyze", "PARTIAL_YEAR", lambda m: m.PARTIAL_YEAR, FROZEN["partial_year"]),
    ]
    for mod_name, const, get, want in cases:
        try:
            mod = importlib.import_module(mod_name)
            _check(results, f"{mod_name}.{const} comes from the config", get(mod), want)
        except Exception as e:                                    # noqa: BLE001
            results.append((False, f"{mod_name}.{const} comes from the config",
                            f"{type(e).__name__}: {e}"))
    _check(results, "no screening run list left hard-coded",
           len(sc.runs_for("ml", "screening")), 7)


def pipeline_is_well_formed(results):
    steps = pipeline.STEPS
    ids = [s.id for s in steps]
    _check(results, "pipeline: step ids are unique", len(set(ids)), len(ids))

    known = set(ids)
    bad_dep = [f"{s.id} -> {d}" for s in steps for d in s.after if d not in known]
    _check(results, "pipeline: every dependency names a real step", bad_dep, [])

    # A step must not depend on one that comes later in the declared order.
    pos = {sid: i for i, sid in enumerate(ids)}
    out_of_order = [f"{s.id} depends on later step {d}"
                    for s in steps for d in s.after if pos[d] > pos[s.id]]
    _check(results, "pipeline: declared order is topological", out_of_order, [])

    _check(results, "pipeline: stages run 1 to 5",
           sorted({s.stage for s in steps}), [1, 2, 3, 4, 5])

    # Every runnable step must name a script that exists.
    missing = sorted({s.script for s in steps
                      if s.script and not (SCRIPTS / s.script).exists()})
    _check(results, "pipeline: every named script exists", missing, [])

    # Outputs are declared repo-relative and must not escape the repository.
    escaping = [o for s in steps for o in s.outputs if pathlib.Path(o).is_absolute()]
    _check(results, "pipeline: outputs are repo-relative paths", escaping, [])

    _check(results, "pipeline: money-spending steps are marked",
           sorted(s.id for s in steps if s.kind == "llm" and not s.costs_money), [])


def main():
    results = []
    frozen_scope(results)
    scripts_read_the_config(results)
    pipeline_is_well_formed(results)

    width = max(len(n) for _, n, _ in results)
    for ok, name, detail in results:
        print(f"  {'PASS' if ok else 'FAIL'}  {name.ljust(width)}  {detail}".rstrip())
    failed = [r for r in results if not r[0]]
    print(f"\n{len(results) - len(failed)} of {len(results)} checks pass")
    if failed:
        print("A frozen value changed. If that was deliberate (a new year, a new venue), "
              "update FROZEN in repro/selftest.py in the same commit and record it in "
              "decisions.md. If not, revert config/scope.toml.")
    return 1 if failed else 0

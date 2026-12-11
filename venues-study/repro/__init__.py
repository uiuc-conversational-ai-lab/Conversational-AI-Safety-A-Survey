"""Reproducibility module for the conversational-AI-safety coding study.

What it is for: running the pipeline in the right order, seeing what is built and
what is stale, adding the next proceedings year, and recording what produced a
result. The study's work is done by the scripts in scripts/; this package
orchestrates and documents them rather than reimplementing any of it.

    python -m repro status                    what is built, what is stale
    python -m repro plan --stage 5            the commands, in order, nothing run
    python -m repro run --stage 5             run them
    python -m repro extend --venue iclr --year 2027
    python -m repro verify                   the committed checks
    python -m repro provenance                versions, prompt hashes, table digests
    python -m repro selftest                  the module's own checks

Start at docs/PIPELINE.md.
"""
__version__ = "0.1.0"

import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]

CONFIG = ROOT / "config"
SCOPE_TOML = CONFIG / "scope.toml"

DATA = ROOT / "data"
RAW = DATA / "raw"
INTERIM = DATA / "interim"
DB = DATA / "db"
ANALYSIS = DB / "analysis"
FIGURES = DB / "figures"

PROMPTS = ROOT / "prompts"
SCHEMAS = ROOT / "schemas"
SCRIPTS = ROOT / "scripts"
RUNS = ROOT / "runs"
ANNOTATION = ROOT / "annotation"
REPRO_STATE = RUNS / "repro"

LOG = RUNS / "LOG.md"
DECISIONS = ROOT / "decisions.md"
INSTRUCTIONS = ROOT / "INSTRUCTIONS_ML.md"
COUNTS = ROOT / "counts.csv"
COUNTS_NLP = ROOT / "counts_nlp.csv"
OFFICIAL_COUNTS = ROOT / "official_counts.csv"
RESULTS_MD = ROOT / "results_coding.md"


def rel(path):
    """A path as written in the repository, for printing."""
    path = pathlib.Path(path)
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


"""Helpers shared by the scripts in this directory.

Only functions that were already byte-identical in several scripts, and only where a
copy drifting would change a number rather than just style:

  norm_title  the title-matching key: build_conferences.py, build_database.py and
              build_icml.py use it to decide whether two rows are the same paper
              (the journal-presentation dedup, the cross-venue duplicate check)
  wilson      the 95% Wilson interval of INSTRUCTIONS_ML.md Section 9, shared by
              analyze.py and analyze_nlp_study.py, which differed only in rounding
  now         a UTC timestamp

Not here: `arg()`, the two-line argv parser in 12 scripts. Eleven copies are identical
but recall_audit_sample.py's coerces to the default's type, and sharing it would remove
no risk of a wrong number. It does ignore a mistyped flag in silence rather than
refusing it; fixing that means moving those CLIs to argparse, which changes how each
behaves and is the study team's call.

Imported as `_common` because scripts/ is on sys.path when a script here runs. The
leading underscore marks it a helper, not a pipeline step.
"""
import datetime
import math
import re
import unicodedata


def now():
    """The current time, UTC, ISO-8601."""
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def norm_title(t):
    """A title reduced to its matchable core: NFKD, lower-cased, non-alphanumerics to
    single spaces. Two titles are "the same paper" when these are equal."""
    t = unicodedata.normalize("NFKD", t or "").lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def wilson(k, n, z=1.96, digits=2):
    """95% Wilson interval for a share, as Section 9 requires.

    Returns (share, lo, hi) as percentages, rounded to `digits`. n == 0 gives nan,
    never a zero: no papers is not a share of zero.
    """
    if n == 0:
        return (float("nan"), float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(100 * p, digits),
            round(100 * max(0, c - h), digits),
            round(100 * min(1, c + h), digits))
